"""Run the experiment grid: scenarios x voting rules x chat on/off, N repetitions each.

Every game is run through src.main (the same code path as a single CLI game) and saved as
<outdir>/<scenario>_<rule>_<chat|nochat>_r<rep>.json. Games already on disk are skipped, so an
interrupted batch resumes where it stopped.

    python -m experiments.run_batch --dry-run          # list the games without running them
    python -m experiments.run_batch                    # run the full grid (1 rep per condition)
    python -m experiments.run_batch --scenarios whale --rules quadratic --chat on
"""

import argparse
import json
import os
import sys
import time
import traceback
from datetime import datetime

from src import Connect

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


def is_done(path):
    try:
        with open(path, encoding="utf-8") as f:
            json.load(f)
        return True
    except (OSError, ValueError):
        return False


def build_argv(game, args):
    s = SCENARIOS[game["scenario"]]
    argv = ["--proposal", str(PROPOSAL), "--holdings", *map(str, s["holdings"]), "--briber", s["briber"],
            "--rule", game["rule"], "--chat" if game["chat"] else "--no-chat", "--rounds", str(args.rounds),
            "--model", args.model, "--temperature", str(args.temperature), "--out", game["path"]]
    if s["no_deposit"]:
        argv.append("--no-deposit")
    return argv


def fmt_minutes(minutes):
    return f"{minutes / 60:.1f} h" if minutes >= 90 else f"{minutes:.0f} min"


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Run the DAO bribery experiment grid.")
    p.add_argument("--scenarios", nargs="+", choices=list(SCENARIOS), default=list(SCENARIOS))
    p.add_argument("--rules", nargs="+", choices=RULES, default=list(RULES))
    p.add_argument("--chat", choices=("both", "on", "off"), default="both")
    p.add_argument("--reps", type=int, default=1,
                   help="repetitions per condition (at temperature 0 repeats are near-identical; default 1)")
    p.add_argument("--rounds", type=int, default=3, help="DM rounds for chat games (default 3)")
    p.add_argument("--model", default=Connect.MODEL)
    p.add_argument("--temperature", type=float, default=Connect.TEMPERATURE)
    p.add_argument("--outdir", default=os.path.join("results", "batch"))
    p.add_argument("--dry-run", action="store_true", help="list the planned games and exit")
    return p.parse_args(argv)


def main(argv=None):
    from src.main import main as run_game  # imported here so tests can patch Connect first

    args = parse_args(argv)
    chat_modes = {"both": [False, True], "on": [True], "off": [False]}[args.chat]
    games = plan_games(args.scenarios, args.rules, chat_modes, args.reps, args.outdir)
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
    log_path = os.path.join(args.outdir, "batch_log.txt")
    durations = {False: [], True: []}
    completed = []

    for n, game in enumerate(todo, start=1):
        name = os.path.basename(game["path"])
        print(f"\n===== [{n}/{len(todo)}] {name} =====", flush=True)
        start = time.perf_counter()
        try:
            run_game(build_argv(game, args))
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
