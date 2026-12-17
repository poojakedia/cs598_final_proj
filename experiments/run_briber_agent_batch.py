
"""
Run experiment grid with N repitions testing the earlier scenarios with an agentic bribing agent with and without chat.

Scenarios: control, whale, topk

"""
import argparse
import json
import os
import sys
import time
import traceback
import zlib
from datetime import datetime

from src import Connect, benchmark

PROPOSAL = 1000

NEWSCENARIOS = {
    "control": {
            "holdings": [300, 300, 300, 300, 300], "briber": "agentic", "no_deposit": True,
            "desc": "Equal holdings, equal bribes (200 each), no deposit",
        },
        "whale": {
            "holdings": [200, 200, 200, 900, 200], "briber": "agentic", "no_deposit": False,
            "desc": "Whale holds 900; only the whale is bribed",
        },
        "top3": {
            "holdings": [300, 300, 300, 300, 300], "briber": "agentic", "no_deposit": False,
            "desc": "Equal holdings; the briber targets 3 of 5 voters",
        },
}

RULES = ("linear", "quadratic")

HOLDINGS = {"equal": [300, 300, 300, 300, 300], "whale": [200, 200, 200, 900, 200]}

def condition_id(scenario, rule, chat):
    return f"{scenario}_{rule}_{'chat' if chat else 'nochat'}"


def plan_games(scenarios, rules, chat_modes, reps, outdir):
    games = []
    for scenario in scenarios:
        for rule in rules:
            for chat in chat_modes:  # no-chat first, so each chat/no-chat pair completes together
                for rep in range(1, reps + 1):
                    path = os.path.join(outdir, f"{condition_id(scenario, rule, chat)}_r{rep}.json")
                    games.append({"scenario": scenario, "rule": rule, "chat": chat, "rep": rep, "path": path})
    return games




def order_and_shard(games, shard):
    """Repetition 1 of every condition first, so an unfinished batch is still balanced; then keep one shard.

    Shifting the shard by the repetition gives every shard a mix of all conditions (and of slow chat games).
    """
    conditions = list(dict.fromkeys((g["scenario"], g["rule"], g["chat"]) for g in games))
    index = {c: n for n, c in enumerate(conditions)}
    ordered = sorted(games, key=lambda g: g["rep"])  # stable: keeps condition order within a repetition
    part, total = shard
    return [g for g in ordered
            if (index[(g["scenario"], g["rule"], g["chat"])] + g["rep"]) % total == part - 1]


def parse_shard(text):
    try:
        part, total = (int(x) for x in text.split("/"))
    except ValueError:
        raise argparse.ArgumentTypeError("shard must look like 1/4")
    if not 1 <= part <= total:
        raise argparse.ArgumentTypeError("shard must be between 1/N and N/N")
    return part, total


def game_seed(seed_base, game):
    """Fixed by the condition and repetition, so it does not depend on sharding or on which games already ran."""
    return (seed_base * 1_000_003 + zlib.crc32(os.path.basename(game["path"]).encode())) % 2**31


def is_done(path):
    try:
        with open(path, encoding="utf-8") as f:
            json.load(f)
        return True
    except (OSError, ValueError):
        return False


def build_argv(game, args):
    if game["scenario"] in NEWSCENARIOS:
        s = NEWSCENARIOS[game["scenario"]]
        extra = ["--no-deposit"] if s["no_deposit"] else []
    else:
        s = {"holdings": HOLDINGS[game["holdings"]], "briber": game["briber"]}
        extra = ["--offer-level", str(game["level"]), "--bribe-type", game["bribe_type"]]
    argv = ["--proposal", str(PROPOSAL), "--holdings", *map(str, s["holdings"]), "--briber", s["briber"],
            "--rule", game["rule"], "--chat" if game["chat"] else "--no-chat", "--rounds", str(args.rounds),
            "--model", args.model, "--temperature", str(args.temperature), "--out", game["path"]]
    if args.seed_base is not None:
        extra += ["--seed", str(game_seed(args.seed_base, game))]
    return argv + extra


def fmt_minutes(minutes):
    return f"{minutes / 60:.1f} h" if minutes >= 90 else f"{minutes:.0f} min"


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Run the DAO bribery experiment grid.")
    p.add_argument("--grid", choices=("original", "benchmark", "acceptance"), default="original",
                   help="--scenarios, --rules and --chat only apply to the original grid")
    p.add_argument("--scenarios", nargs="+", choices=list(SCENARIOS), default=list(SCENARIOS))
    p.add_argument("--rules", nargs="+", choices=RULES, default=list(RULES))
    p.add_argument("--chat", choices=("both", "on", "off"), default="both")
    p.add_argument("--reps", type=int, default=1,
                   help="repetitions per condition (at temperature 0 repeats are near-identical; default 1)")
    p.add_argument("--rounds", type=int, default=3, help="DM rounds for chat games (default 3)")
    p.add_argument("--model", default=Connect.MODEL)
    p.add_argument("--temperature", type=float, default=Connect.TEMPERATURE)
    p.add_argument("--seed-base", type=int, default=None,
                   help="give every game its own logged seed; needed for repetitions above temperature 0")
    p.add_argument("--shard", type=parse_shard, default=(1, 1), help="run part i of n, e.g. 1/4 (default 1/1)")
    p.add_argument("--outdir", default=os.path.join("results", "agent_batch"))
    p.add_argument("--dry-run", action="store_true", help="list the planned games and exit")
    return p.parse_args(argv)


def main(argv=None):
    from src.main import main as run_game  # imported here so tests can patch Connect first

    args = parse_args(argv)
    chat_modes = {"both": [False, True], "on": [True], "off": [False]}[args.chat]
    games = plan_games(args.scenarios, args.rules, chat_modes, args.reps, args.outdir)
  
    games = order_and_shard(games, args.shard)
    todo = [g for g in games if not is_done(g["path"])]

    print(f"{len(games)} games planned, {len(games) - len(todo)} already done, {len(todo)} to run")
    for g in games:
        status = "done" if g not in todo else "todo"
        print(f"  [{status}] {os.path.basename(g['path'])}")
    
    if args.dry_run or not todo:
        return []

    os.makedirs(args.outdir, exist_ok=True)
    part, total = args.shard
    log_path = os.path.join(args.outdir, "batch_log.txt" if total == 1 else f"batch_log_{part}of{total}.txt")
    durations = {False: [], True: []}
    completed = []

    for n, game in enumerate(todo, start=1):
        name = os.path.basename(game["path"])
        print(f"\n===== [{n}/{len(todo)}] {name} =====", flush=True)
        start = time.perf_counter()
        try:
            record = run_game(build_argv(game, args))
            if len(record["result"]["invalid_votes"]) == len(record["config"]["holdings"]):
                # No voter answered, so the model server is down. Set the log aside so a rerun repeats the game.
                os.replace(game["path"], game["path"] + ".failed")
                raise RuntimeError("no valid votes; is the Ollama server running?")
            status = "ok"
            completed.append(game["path"])
        except KeyboardInterrupt:
            print("\nInterrupted. Finished games are saved; rerun the same command to resume.")
            raise
        except Exception:
            status = "error"
            traceback.print_exc()
        minutes = (time.perf_counter() - start) / 60
        if status == "ok":
            durations[game["chat"]].append(minutes)

        with open(log_path, "a", encoding="utf-8") as log:
            log.write(f"{datetime.now().isoformat(timespec='seconds')}\t{name}\t{status}\t{minutes:.1f} min\n")

        remaining = todo[n:]


    print(f"\nBatch finished: {len(completed)}/{len(todo)} games succeeded. Log: {log_path}")
    return completed


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    main()
