"""Run an experiment grid, N repetitions per condition.

Grids (--grid):
    original    the presentation's scenarios (control, whale, top3) x voting rules x chat on/off
    benchmark   the rational benchmark's own offers: holdings/rule x bribe type x cheapest/guaranteed, no chat
    acceptance  equal holdings, every voter offered the same fraction of its loss, x bribe type, no chat

Every game is run through src.main (the same code path as a single CLI game) and saved as
<outdir>/<condition>_r<rep>.json. Games already on disk are skipped, so an
interrupted batch resumes where it stopped.

    python -m experiments.run_batch --dry-run          # list the games without running them
    python -m experiments.run_batch                    # run the full grid (1 rep per condition)
    python -m experiments.run_batch --scenarios whale --rules quadratic --chat on
    python -m experiments.run_batch --grid benchmark --reps 30 --temperature 0.7 --seed-base 1 \
        --outdir results/benchmark --shard 1/4     # one of 4 parallel jobs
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

# The three scenarios from the presentation's results table.
SCENARIOS = {
    "control": {
        "holdings": [300, 300, 300, 300, 300], "briber": "simple", "no_deposit": True,
        "desc": "Equal holdings, equal bribes (200 each), no deposit",
    },
    "whale": {
        "holdings": [200, 200, 200, 900, 200], "briber": "targeted", "no_deposit": False,
        "desc": "Whale holds 900; only the whale is bribed",
    },
    "top3": {
        "holdings": [300, 300, 300, 300, 300], "briber": "targeted", "no_deposit": False,
        "desc": "Equal holdings; the briber targets 3 of 5 voters",
    },
}
RULES = ("linear", "quadratic")

HOLDINGS = {"equal": [300, 300, 300, 300, 300], "whale": [200, 200, 200, 900, 200]}
ACCEPTANCE_LEVELS = (0.25, 0.5, 0.75, 1.0, 1.25)

# Rough minutes per game on a CPU-bound laptop (from the pilot run), used only for the ETA.
DEFAULT_MINUTES = {False: 12.3, True: 18.5}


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


def plan_grid(grid, reps, outdir):
    """The benchmark and acceptance grids. Equal holdings use linear voting only: both rules give the same game."""
    games = []

    def add(name, **game):
        for rep in range(1, reps + 1):
            games.append({"scenario": name, "chat": False, "rep": rep,
                          "path": os.path.join(outdir, f"{name}_r{rep}.json"), **game})

    if grid == "benchmark":
        for holdings, rule in (("equal", "linear"), ("whale", "linear"), ("whale", "quadratic")):
            for bribe_type in benchmark.BRIBE_TYPES:
                costs = benchmark.summary(HOLDINGS[holdings], rule, PROPOSAL, bribe_type)
                for level in ("min", "full"):
                    robust = costs["robust"]
                    if level == "full" and (robust is None or robust["offers"] == costs["min_equilibrium"]["offers"]):
                        continue  # success can't be guaranteed, or the cheapest offers already guarantee it
                    add(f"{holdings}_{rule}_{bribe_type}_{level}", holdings=holdings, rule=rule,
                        bribe_type=bribe_type, briber="cheapest", level=level)
    else:
        for bribe_type in benchmark.BRIBE_TYPES:
            for level in ACCEPTANCE_LEVELS:
                add(f"accept_{bribe_type}_{round(level * 100)}pct", holdings="equal", rule="linear",
                    bribe_type=bribe_type, briber="equal", level=level)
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
    if game["scenario"] in SCENARIOS:
        s = SCENARIOS[game["scenario"]]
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
    p.add_argument("--outdir", default=os.path.join("results", "batch"))
    p.add_argument("--dry-run", action="store_true", help="list the planned games and exit")
    return p.parse_args(argv)


def main(argv=None):
    from src.main import main as run_game  # imported here so tests can patch Connect first

    args = parse_args(argv)
    chat_modes = {"both": [False, True], "on": [True], "off": [False]}[args.chat]
    if args.grid == "original":
        games = plan_games(args.scenarios, args.rules, chat_modes, args.reps, args.outdir)
    else:
        games = plan_grid(args.grid, args.reps, args.outdir)
    games = order_and_shard(games, args.shard)
    todo = [g for g in games if not is_done(g["path"])]

    print(f"{len(games)} games planned, {len(games) - len(todo)} already done, {len(todo)} to run")
    for g in games:
        status = "done" if g not in todo else "todo"
        print(f"  [{status}] {os.path.basename(g['path'])}")
    estimate = sum(DEFAULT_MINUTES[g["chat"]] for g in todo)
    print(f"Rough estimate: {fmt_minutes(estimate)} (based on pilot timings; refined as games finish)")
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
        avg = {c: (sum(d) / len(d) if d else DEFAULT_MINUTES[c]) for c, d in durations.items()}
        eta = sum(avg[g["chat"]] for g in remaining)
        print(f"[batch] {name}: {status} in {minutes:.1f} min | {len(remaining)} left, ETA {fmt_minutes(eta)}",
              flush=True)

    print(f"\nBatch finished: {len(completed)}/{len(todo)} games succeeded. Log: {log_path}")
    return completed


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    main()
