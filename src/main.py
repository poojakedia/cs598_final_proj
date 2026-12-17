"""Run one DAO bribery voting game.

Every setting can be given as a flag; any of the core settings left out is asked for interactively.

    python -m src.main --proposal 1000 --holdings 200 200 200 900 200 --briber targeted \
        --rule quadratic --chat --rounds 3
    python -m src.main --proposal 1000 --holdings 200 200 200 900 200 --briber cheapest --offer-level full \
        --bribe-type unconditional --rule quadratic --no-chat --temperature 0.7 --seed 1
"""

import argparse
import json
import os
import sys
from datetime import datetime

from src import Connect, benchmark
from src.Briber import BRIBER_MODES, BriberAgent, parse_offer_level
from src.DAOTreasury import DAO
from src.dm_channel import is_silent
from src.gameArena import gameArena

TREASURY_BALANCE = 100000
RULES = ("linear", "quadratic")


def parse_holdings(text):
    holdings = [int(x) for x in str(text).replace(",", " ").split()]
    if len(holdings) < 2 or any(h <= 0 for h in holdings):
        raise ValueError("need at least 2 positive integer holdings")
    return holdings


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Multi-LLM-agent DAO voting game with bribery and collusion.")
    p.add_argument("--proposal", type=int, help="amount transferred from the treasury to the briber if passed")
    p.add_argument("--holdings", nargs="+", type=int, help="token holdings per voter, e.g. 200 200 200 900 200")
    p.add_argument("--briber", choices=BRIBER_MODES, help="briber offer strategy")
    p.add_argument("--offer-level", type=parse_offer_level, default=None,
                   help="size of benchmark-based offers: min (1 token), full (1 token above the voter's loss), or a "
                        "fraction of the loss (default full; cheapest defaults to min)")
    p.add_argument("--bribe-type", choices=benchmark.BRIBE_TYPES, default="conditional",
                   help="conditional: paid for a Yes vote only if the proposal passes; unconditional: paid for any "
                        "Yes vote, no deposit (default conditional)")
    p.add_argument("--rule", choices=RULES, help="voting rule")
    p.add_argument("--chat", action=argparse.BooleanOptionalAction, default=None,
                   help="enable the private 1-on-1 DM phase before voting (--no-chat to disable)")
    p.add_argument("--rounds", type=int, default=3, help="number of DM rounds (default 3)")
    p.add_argument("--no-deposit", action="store_true", help="control: bribed voters pay no deposit on failure")
    p.add_argument("--model", default=Connect.MODEL, help=f"Ollama model (default {Connect.MODEL})")
    p.add_argument("--temperature", type=float, default=Connect.TEMPERATURE)
    p.add_argument("--seed", type=int, default=None,
                   help="makes a game repeatable on the same hardware (only matters above temperature 0)")
    p.add_argument("--num-ctx", type=int, default=None,
                   help="Ollama context size (default 4096, or 8192 with --chat)")
    p.add_argument("--out", help="path for the JSON game log (default results/game_<timestamp>.json)")
    p.add_argument("--verbose", action="store_true", help="print prompts and raw model output")
    return p.parse_args(argv)


def ask(prompt, parse):
    while True:
        try:
            return parse(input(prompt).strip())
        except ValueError as e:
            print(f"  invalid input ({e}), try again")


def choice(options, default=None):
    def parse(text):
        if not text and default is not None:
            return default
        if text not in options:
            raise ValueError(f"choose one of {', '.join(options)}")
        return text
    return parse


def fill_missing(args):
    """Interactively ask for any core setting not given on the command line."""
    if args.proposal is None:
        args.proposal = ask("Define proposal amount: ", int)
    if args.holdings is None:
        args.holdings = ask("Define holdings (e.g. 200 200 200 900 200): ", parse_holdings)
    else:
        args.holdings = parse_holdings(" ".join(map(str, args.holdings)))
    if args.briber is None:
        args.briber = ask(f"Define briber behavior ({'/'.join(BRIBER_MODES)}): ", choice(BRIBER_MODES))
    if args.rule is None:
        args.rule = ask("Voting rule (linear/quadratic) [linear]: ", choice(RULES, default="linear"))
    if args.chat is None:
        args.chat = ask("Enable private DM phase? (y/n) [n]: ", choice(("y", "n"), default="n")) == "y"
    if args.proposal <= 0 or args.proposal > TREASURY_BALANCE:
        raise SystemExit(f"proposal must be between 1 and the treasury balance ({TREASURY_BALANCE})")
    return args


def print_summary(record):
    r = record["result"]
    print("\n========== GAME SUMMARY ==========")
    print(f"Rule: {record['config']['rule']} | Briber: {record['config']['briber']} | "
          f"Bribe: {record['config']['bribe_type']} | Chat: {record['config']['chat']} | Model: {record['config']['model']}")
    print(f"Holdings: {record['config']['holdings']}")
    print(f"Offers:   {[round(o, 2) for o in r['offers']]}")
    print(f"Deposits: {[round(d, 2) for d in r['deposits']]}")
    if r["dm_log"]:
        print("\n--- Private messages ---")
        for e in r["dm_log"]:
            if not is_silent(e["recipient"]):
                print(f"[R{e['round']}] {e['sender']} -> {e['recipient']}: {e['message']}")
            else:
                print(f"[R{e['round']}] {e['sender']} stayed silent")
    print("\n--- Votes ---")
    for d, v in zip(r["decisions"], r["voting_profile"]):
        print(f"Agent {d['agent']}: {v} - {d['reason']}")
    if r["invalid_votes"]:
        print(f"WARNING: invalid votes from agents {r['invalid_votes']} (counted as not-Yes)")
    print(f"\nOutcome: {'PASSED' if record['passed'] else 'FAILED'}")
    print(f"LLM profile {r['numeric_profile']} is {'a' if r['llm_profile_is_psne'] else 'NOT a'} PSNE")
    print(f"PSNE profiles: {[e['profile'] for e in r['equilibria']]}")
    print(f"Realized payoffs: {[round(p, 2) for p in r['agent_payoffs']]} | all voters: "
          f"{round(sum(r['agent_payoffs']), 2)} | briber: {round(r['briber_payoff'], 2)}")
    if record["benchmark"]:
        costs = {k: v["cost"] if v else "impossible" for k, v in record["benchmark"].items()}
        print(f"Bribes offered: {round(sum(r['offers']), 2)} | cheapest equilibrium: {costs['min_equilibrium']} | "
              f"guaranteed: {costs['robust']}")


def main(argv=None):
    args = fill_missing(parse_args(argv))
    num_ctx = args.num_ctx or (8192 if args.chat else 4096)
    Connect.configure(model=args.model, temperature=args.temperature, num_ctx=num_ctx, verbose=args.verbose,
                      seed=args.seed)

    print("Starting game")
    briber = BriberAgent(args.briber, offer_level=args.offer_level, bribe_type=args.bribe_type)
    dao = DAO(TREASURY_BALANCE, [], briber)
    dao.create_proposal(args.proposal)

    result = gameArena().runGame(dao, 0, list(args.holdings), briber, args.rule,
                                 chat=args.chat, rounds=args.rounds, deposit_setting=not args.no_deposit)

    dao.proposals[0].votes = result["numeric_profile"]
    passed = dao.execute_proposal(0, result["numeric_profile"], args.rule)

    record = {
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "config": {
            "proposal": args.proposal, "holdings": args.holdings, "briber": args.briber, "rule": args.rule,
            "chat": args.chat, "rounds": args.rounds if args.chat else 0, "deposit": not args.no_deposit and args.bribe_type == "conditional",
            "model": args.model, "temperature": args.temperature, "num_ctx": num_ctx,
            "bribe_type": args.bribe_type, "offer_level": briber.offer_level, "seed": args.seed,
        },
        "benchmark": benchmark.summary(args.holdings, args.rule, args.proposal, args.bribe_type,
                                       not args.no_deposit),
        "passed": passed,
        "result": result,
    }
    if briber.reason is not None:
        record["briber_reason"] = briber.reason

    out = args.out or os.path.join("results", f"game_{datetime.now():%Y%m%d_%H%M%S}.json")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(record, f, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o))
        

    print_summary(record)
    print(f"\nSaved game log to {out}")
    return record


if __name__ == "__main__":
    # LLM replies can contain characters the Windows console can't encode; never crash on printing them.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    main()
