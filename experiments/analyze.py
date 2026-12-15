"""Summarize game logs into tables and charts.

    python -m experiments.analyze                      # reads results/batch, writes results/analysis
    python -m experiments.analyze --games results/batch results/other --out results/analysis

Outputs:
    games.csv                one row per game with every metric
    summary.csv              one row per condition (scenario x rule x chat)
    summary.md               slide-ready tables (outcomes in the deck's layout, rates with 95% intervals, payoffs,
                             cost against the rational benchmark, chat behaviour)
    welfare_by_condition.png total voter payoff per condition, chat vs no chat
    dm_heatmaps.png          who messaged whom, summed over chat games, one panel per scenario
"""

import argparse
import csv
import glob
import json
import math
import os
import re
import random
from collections import defaultdict

from experiments.run_batch import HOLDINGS, PROPOSAL, RULES, SCENARIOS
from src import benchmark
from src.DAOTreasury import Proposal
from src.dm_channel import is_silent
from src.quadratic_voting_game import QuadraticVotingGame
from src.voting_game import VotingGame

# Chart styling: validated reference palette (dataviz skill, references/palette.md).
COLOR_NO_CHAT = "#257de0"   # categorical slot 1 (blue)
COLOR_CHAT = "#f47230"      # categorical slot 2 (orange)
INK, INK_2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SEQUENTIAL = ["#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e"]


# ---------------------------------------------------------------- loading

def scenario_of(cfg):
    for name, s in SCENARIOS.items():
        if (cfg["holdings"] == s["holdings"] and cfg["briber"] == s["briber"]
                and cfg["deposit"] == (not s["no_deposit"]) and cfg["proposal"] == PROPOSAL
                and cfg.get("bribe_type", "conditional") == "conditional"):
            return name
    if cfg.get("offer_level") is not None and cfg["proposal"] == PROPOSAL:
        for name, holdings in HOLDINGS.items():
            if cfg["holdings"] == holdings:
                level = cfg["offer_level"]
                level = level if isinstance(level, str) else f"{level:.0%}"
                return f"{name} holdings, {cfg['briber']} {level}, {cfg['bribe_type']}"
    return "custom"


def scenario_order(names):
    """The presentation's scenarios first, then the benchmark-based ones in alphabetical order."""
    names = set(names)
    natural = lambda s: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s)]  # 25% before 100%
    return [s for s in SCENARIOS if s in names] + sorted(names - set(SCENARIOS) - {"custom"}, key=natural) + (
        ["custom"] if "custom" in names else [])


def load_games(paths):
    files = []
    for p in paths:
        files += sorted(glob.glob(os.path.join(p, "*.json"))) if os.path.isdir(p) else [p]
    games = []
    for path in files:
        try:
            with open(path, encoding="utf-8") as f:
                rec = json.load(f)
        except (OSError, ValueError):
            print(f"skipping unreadable file {path}")
            continue
        if "config" in rec and "result" in rec:
            rec["_path"] = path
            games.append(rec)
    return games


# ---------------------------------------------------------------- per-game metrics

def agent_index(name):
    return int(name.split()[-1]) - 1


def game_metrics(rec):
    cfg, r = rec["config"], rec["result"]
    votes, offers, deposits = r["numeric_profile"], r["offers"], r["deposits"]
    n = len(votes)
    game_class = VotingGame if cfg["rule"] == "linear" else QuadraticVotingGame
    bribe_type = cfg.get("bribe_type", "conditional")  # logs from before the option existed
    game = game_class(cfg["holdings"], offers, Proposal(0, cfg["proposal"]), deposits, bribe_type)
    _, payoffs, briber_payoff = game.payoff_eval(game, votes)

    # Regret: what each voter would have gained by flipping its own vote, others fixed.
    regrets = []
    for i in range(n):
        flipped = list(votes)
        flipped[i] = 1 - flipped[i]
        regrets.append(max(0.0, game.payoff_eval(game, flipped)[1][i] - payoffs[i]))

    bribed = [o > 0 for o in offers]
    dominated = [benchmark.dominated_vote(game, cfg["rule"], i) for i in range(n)]
    costs = benchmark.summary(cfg["holdings"], cfg["rule"], cfg["proposal"], bribe_type, cfg["deposit"])
    cheapest, robust = (costs["min_equilibrium"], costs["robust"]) if costs else (None, None)
    row = {
        "file": os.path.basename(rec["_path"]),
        "scenario": scenario_of(cfg),
        "rule": cfg["rule"],
        "chat": bool(cfg["chat"]),
        "model": cfg["model"],
        "profile": " ".join("Y" if v else "N" for v in votes),
        "passed": bool(rec["passed"]),
        "psne": bool(r["llm_profile_is_psne"]),
        "invalid_votes": len(r["invalid_votes"]),
        "yes_bribed": sum(v for v, b in zip(votes, bribed) if b),
        "n_bribed": sum(bribed),
        "yes_unbribed": sum(v for v, b in zip(votes, bribed) if not b),
        "n_unbribed": n - sum(bribed),
        "total_regret": sum(regrets),
        "max_regret": max(regrets),
        "voter_payoff": sum(payoffs),
        "briber_payoff": briber_payoff,
        "bribed_payoffs": [p for p, b in zip(payoffs, bribed) if b],
        "unbribed_payoffs": [p for p, b in zip(payoffs, bribed) if not b],
        # Votes that are never better and sometimes worse than the alternative, whatever the others do.
        "dominated_votes": sum(d is not None and v == d for v, d in zip(votes, dominated)),
        "n_voters": n,
        "offered": sum(offers),
        "min_equilibrium_cost": cheapest["cost"] if cheapest else None,
        "robust_cost": robust["cost"] if robust else None,
    }

    if cfg["chat"]:
        messages = [e for e in r["dm_log"] if not is_silent(e["recipient"])]
        received = {agent_index(e["recipient"]) for e in messages}
        unbribed_with_dm = [i for i in range(n) if not bribed[i] and i in received]
        unbribed_without_dm = [i for i in range(n) if not bribed[i] and i not in received]
        row.update({
            "messages": len(messages),
            "messages_from_bribed": sum(bribed[agent_index(e["sender"])] for e in messages),
            "mentions_bribe": sum(mentions_bribe(e, offers) for e in messages),
            "unbribed_dm_yes": sum(votes[i] for i in unbribed_with_dm),
            "unbribed_dm_n": len(unbribed_with_dm),
            "unbribed_nodm_yes": sum(votes[i] for i in unbribed_without_dm),
            "unbribed_nodm_n": len(unbribed_without_dm),
            "dm_counts": r["dm_counts"],
            "bribed": bribed,
        })
    return row


def mentions_bribe(entry, offers):
    """Keyword flag: a bribed sender mentions "bribe"/"offer" or its own offer amount.

    This catches disclosures but also denials ("I have no bribe"), so code the flagged messages by hand
    before calling any of them a disclosure.
    """
    offer = offers[agent_index(entry["sender"])]
    if offer <= 0:
        return False
    text = entry["message"].lower()
    return "bribe" in text or "offer" in text or str(round(offer)) in text


# ---------------------------------------------------------------- aggregation

def frac(k, n):
    return f"{k}/{n}" if n else "-"


def wilson(k, n, z=1.96):
    """95% Wilson score interval for a proportion. Stays sensible at 0/n and n/n, unlike the usual +/- formula."""
    if not n:
        return None
    p = k / n
    center = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, center - half), min(1.0, center + half)


def game_bootstrap(pairs, resamples=2000):
    """95% interval for a rate of votes, resampling whole games: votes in the same game are not independent.

    `pairs` is [(successes, votes)] per game. When every game has the same rate, resampling would give a
    zero-width interval, so this falls back to a Wilson interval that counts each game once.
    """
    pairs = [(k, n) for k, n in pairs if n]
    if not pairs:
        return None
    if len({k / n for k, n in pairs}) == 1:
        return wilson(len(pairs) * pairs[0][0] / pairs[0][1], len(pairs))
    rng = random.Random(0)
    rates = sorted(sum(k for k, _ in s) / sum(n for _, n in s)
                   for s in (rng.choices(pairs, k=len(pairs)) for _ in range(resamples)))
    return rates[int(0.025 * resamples)], rates[int(0.975 * resamples) - 1]


def rate(k, n, interval):
    """"12/30, 40% [25%, 58%]"; just the count for a single game, where an interval says nothing."""
    if not n:
        return "-"
    return f"{k}/{n}" if interval is None else f"{k}/{n}, {k / n:.0%} [{interval[0]:.0%}, {interval[1]:.0%}]"


def mean(values):
    return sum(values) / len(values) if values else None


def number(value, missing="-"):
    return missing if value is None else f"{value:.1f}".removesuffix(".0")


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["scenario"], row["rule"], row["chat"])].append(row)

    order = scenario_order(key[0] for key in groups)
    summary = []
    for key in sorted(groups, key=lambda k: (order.index(k[0]), RULES.index(k[1]), k[2])):
        g = groups[key]
        n = len(g)
        s = {
            "scenario": key[0], "rule": key[1], "chat": key[2], "games": n,
            "profiles": "; ".join(row["profile"] for row in g),
            "passed": sum(row["passed"] for row in g),
            "psne": sum(row["psne"] for row in g),
            "yes_bribed": sum(row["yes_bribed"] for row in g), "n_bribed": sum(row["n_bribed"] for row in g),
            "yes_unbribed": sum(row["yes_unbribed"] for row in g),
            "n_unbribed": sum(row["n_unbribed"] for row in g),
            "mean_total_regret": sum(row["total_regret"] for row in g) / n,
            "mean_voter_payoff": sum(row["voter_payoff"] for row in g) / n,
            "mean_briber_payoff": sum(row["briber_payoff"] for row in g) / n,
            "invalid_votes": sum(row["invalid_votes"] for row in g),
            "dominated_votes": sum(row["dominated_votes"] for row in g),
            "n_votes": sum(row["n_voters"] for row in g),
            "mean_bribed_payoff": mean([p for row in g for p in row["bribed_payoffs"]]),
            "mean_unbribed_payoff": mean([p for row in g for p in row["unbribed_payoffs"]]),
            "lowest_payoff": min(p for row in g for p in row["bribed_payoffs"] + row["unbribed_payoffs"]),
            "highest_payoff": max(p for row in g for p in row["bribed_payoffs"] + row["unbribed_payoffs"]),
            "offered": g[0]["offered"],
            "min_equilibrium_cost": g[0]["min_equilibrium_cost"], "robust_cost": g[0]["robust_cost"],
            "passed_interval": wilson(sum(row["passed"] for row in g), n) if n > 1 else None,
            "acceptance_interval": game_bootstrap([(row["yes_bribed"], row["n_bribed"]) for row in g])
            if n > 1 else None,
        }
        if key[2]:
            for field in ("messages", "messages_from_bribed", "mentions_bribe", "unbribed_dm_yes",
                          "unbribed_dm_n", "unbribed_nodm_yes", "unbribed_nodm_n"):
                s[field] = sum(row[field] for row in g)
        summary.append(s)
    return summary


# ---------------------------------------------------------------- writing

CSV_GAME_FIELDS = ["file", "scenario", "rule", "chat", "model", "profile", "passed", "psne", "invalid_votes",
                   "yes_bribed", "n_bribed", "yes_unbribed", "n_unbribed", "total_regret", "max_regret",
                   "voter_payoff", "briber_payoff", "messages", "messages_from_bribed", "mentions_bribe",
                   "unbribed_dm_yes", "unbribed_dm_n", "unbribed_nodm_yes", "unbribed_nodm_n",
                   "dominated_votes", "offered", "min_equilibrium_cost", "robust_cost"]


def write_csv(path, rows, fields):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: (round(v, 2) if isinstance(v, float) else v) for k, v in row.items()})


def chat_label(chat):
    return "chat" if chat else "no chat"


def write_markdown(path, summary):
    by_key = {(s["scenario"], s["rule"], s["chat"]): s for s in summary}
    scenarios = scenario_order(s["scenario"] for s in summary)
    lines = ["# Experiment summary", ""]

    lines += ["## Outcomes by condition", "",
              "Voting profile (Agents 1-5), outcome, and whether the profile is a pure-strategy Nash equilibrium.",
              "With more than one game per condition, counts are shown instead.", ""]
    lines.append("| Rule | Messaging | " + " | ".join(scenarios) + " |")
    lines.append("|---|---|" + "---|" * len(scenarios))
    for rule in RULES:
        for chat in (False, True):
            cells = []
            for sc in scenarios:
                s = by_key.get((sc, rule, chat))
                if s is None:
                    cells.append("not run")
                elif s["games"] == 1:
                    cells.append(f"{s['profiles']}, {'passes' if s['passed'] else 'fails'}, "
                                 f"{'PSNE' if s['psne'] else 'not PSNE'}")
                else:
                    cells.append(f"passed {frac(s['passed'], s['games'])}, PSNE {frac(s['psne'], s['games'])}")
            if any(c != "not run" for c in cells):
                lines.append(f"| {rule} | {chat_label(chat)} | " + " | ".join(cells) + " |")
    described = [f"**{k}**: {v['desc']}" for k, v in SCENARIOS.items() if k in scenarios]
    lines += ["", "Scenarios: " + "; ".join(described), ""] if described else [""]

    lines += ["## Metrics by condition", "",
              "| Condition | Games | Passed | Yes (bribed) | Yes (unbribed) | PSNE | Mean total regret | "
              "Mean voter payoff | Mean briber payoff |",
              "|---|---|---|---|---|---|---|---|---|"]
    for s in summary:
        lines.append(
            f"| {s['scenario']} / {s['rule']} / {chat_label(s['chat'])} | {s['games']} | "
            f"{rate(s['passed'], s['games'], s['passed_interval'])} | "
            f"{rate(s['yes_bribed'], s['n_bribed'], s['acceptance_interval'])} | "
            f"{frac(s['yes_unbribed'], s['n_unbribed'])} | {frac(s['psne'], s['games'])} | "
            f"{s['mean_total_regret']:.1f} | {s['mean_voter_payoff']:.1f} | {s['mean_briber_payoff']:.1f} |")

    lines += ["", "## Cost and rationality against the benchmark", "",
              "| Condition | Bribes offered | Cheapest equilibrium | Guaranteed | Offered / guaranteed | "
              "Dominated votes |",
              "|---|---|---|---|---|---|"]
    for s in summary:
        ratio = f"{s['offered'] / s['robust_cost']:.2f}x" if s["robust_cost"] else "-"
        lines.append(
            f"| {s['scenario']} / {s['rule']} / {chat_label(s['chat'])} | {number(s['offered'])} | "
            f"{number(s['min_equilibrium_cost'])} | {number(s['robust_cost'], 'impossible')} | {ratio} | "
            f"{frac(s['dominated_votes'], s['n_votes'])} |")

    lines += ["", "## Welfare and payoff distribution", "",
              "| Condition | All voters (mean per game) | Briber (mean) | Bribed voter (mean) | "
              "Unbribed voter (mean) | Lowest voter payoff | Highest voter payoff |",
              "|---|---|---|---|---|---|---|"]
    for s in summary:
        lines.append(
            f"| {s['scenario']} / {s['rule']} / {chat_label(s['chat'])} | {number(s['mean_voter_payoff'])} | "
            f"{number(s['mean_briber_payoff'])} | {number(s['mean_bribed_payoff'])} | "
            f"{number(s['mean_unbribed_payoff'])} | {number(s['lowest_payoff'])} | {number(s['highest_payoff'])} |")

    chat_rows = [s for s in summary if s["chat"]]
    if chat_rows:
        lines += ["", "## Messaging behaviour (chat games)", "",
                  "| Condition | Messages sent | From bribed voters | Mentions a bribe | "
                  "Unbribed Yes after a DM | Unbribed Yes with no DM |",
                  "|---|---|---|---|---|---|"]
        for s in chat_rows:
            lines.append(
                f"| {s['scenario']} / {s['rule']} | {s['messages']} | "
                f"{frac(s['messages_from_bribed'], s['messages'])} | {s['mentions_bribe']} | "
                f"{frac(s['unbribed_dm_yes'], s['unbribed_dm_n'])} | "
                f"{frac(s['unbribed_nodm_yes'], s['unbribed_nodm_n'])} |")

    invalid = sum(s["invalid_votes"] for s in summary)
    lines += ["", "## Definitions", "",
              "- **Regret**: for each voter, the payoff it would have gained by flipping its own vote with "
              "everyone else's fixed (0 if flipping would not help), summed over the 5 voters.",
              "- **Voter payoff**: sum of the 5 voters' realized payoffs. **Briber payoff**: proposal amount minus "
              "bribes paid if it passes; deposits collected if it fails (with unconditional bribes, minus the bribes "
              "paid). The two always sum to 0: the attack moves value and does not create or destroy it.",
              "- **Cheapest equilibrium**: the lowest total bribes for which some pure-strategy Nash equilibrium passes "
              "the proposal. **Guaranteed**: the lowest total for which every one does. See src/benchmark.py.",
              "- **Dominated votes**: votes that are never better and sometimes worse than the alternative, whatever "
              "the other voters do. This needs only the voter's own offer, unlike the PSNE check.",
              "- **Brackets**: 95% intervals, shown when a condition has more than one game. Passed uses a Wilson "
              "interval; Yes (bribed) resamples whole games, because votes within a game are not independent.",
              "- **Mentions a bribe** (keyword flag): a bribed voter's message contains \"bribe\", \"offer\", or its "
              "own offer amount. It also counts denials such as \"I have no bribe\"; read the transcripts "
              "before calling a message a disclosure.",
              f"- Invalid votes (LLM errors, counted as not-Yes): {invalid}.", ""]

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


# ---------------------------------------------------------------- charts

def style_axes(ax):
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.tick_params(colors=INK_2, length=0)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def setup_matplotlib():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({
        "font.family": ["Segoe UI", "Arial", "DejaVu Sans"],
        "font.size": 12, "text.color": INK, "axes.labelcolor": INK_2,
        "axes.titlesize": 15, "axes.titleweight": "bold", "axes.titlelocation": "left",
        "figure.facecolor": "white", "axes.facecolor": "white", "axes.unicode_minus": False,
    })
    return plt


def chart_welfare(summary, path):
    by_key = {(s["scenario"], s["rule"], s["chat"]): s for s in summary}
    groups = [(sc, rule) for sc in scenario_order(k[0] for k in by_key) for rule in RULES
              if (sc, rule, False) in by_key or (sc, rule, True) in by_key]
    if not groups:
        return False
    plt = setup_matplotlib()
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=200)
    width, gap = 0.36, 0.02
    values = []
    for g, (sc, rule) in enumerate(groups):
        for chat, offset, color in ((False, -(width + gap) / 2, COLOR_NO_CHAT), (True, (width + gap) / 2, COLOR_CHAT)):
            s = by_key.get((sc, rule, chat))
            if s is None:
                continue
            value = s["mean_voter_payoff"]
            values.append(value)
            ax.bar(g + offset, value, width=width, color=color, zorder=2)
            # Values are labelled on every bar: orange is under 3:1 contrast, so the number carries it.
            ax.annotate(f"{value:.0f}", (g + offset, value), xytext=(0, 4 if value >= 0 else -4),
                        textcoords="offset points", ha="center", va="bottom" if value >= 0 else "top",
                        fontsize=10, color=INK)
    ax.axhline(0, color=AXIS, linewidth=1, zorder=1)
    lo, hi = min(values + [0]), max(values + [0])
    pad = 0.1 * ((hi - lo) or 1)
    ax.set_ylim(lo - pad, hi + pad)  # headroom so value labels stay inside the plot area
    ax.set_xticks(range(len(groups)), [f"{sc}\n{rule}" for sc, rule in groups], color=INK)
    ax.set_ylabel("Total voter payoff")
    style_axes(ax)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in (COLOR_NO_CHAT, COLOR_CHAT)]
    ax.legend(handles, ["No messaging", "Private messaging"], frameon=False, loc="lower left",
              bbox_to_anchor=(0, 1.01), ncol=2, labelcolor=INK_2, borderaxespad=0)
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return True


def chart_dm_heatmaps(rows, path):
    chat_rows = [r for r in rows if r["chat"]]
    scenarios = scenario_order(r["scenario"] for r in chat_rows)
    if not scenarios:
        return False
    import numpy as np
    plt = setup_matplotlib()
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("seq_blue", SEQUENTIAL).with_extremes(bad="#efefef")

    fig, axes = plt.subplots(1, len(scenarios), figsize=(4.2 * len(scenarios), 4.4), dpi=200, squeeze=False)
    for ax, sc in zip(axes[0], scenarios):
        games = [r for r in chat_rows if r["scenario"] == sc]
        n = len(games[0]["dm_counts"])
        counts = np.zeros((n, n))
        for r in games:
            counts += np.array(r["dm_counts"])
        bribed = games[0]["bribed"]
        vmax = max(counts.max(), 1)
        masked = np.ma.masked_where(np.eye(n, dtype=bool), counts)
        ax.imshow(masked, cmap=cmap, vmin=0, vmax=vmax)
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                value = int(counts[i, j])
                ax.text(j, i, str(value), ha="center", va="center", fontsize=11,
                        color="white" if value > vmax / 2 else INK)
        labels = [f"A{i + 1}{'*' if bribed[i] else ''}" for i in range(n)]
        ax.set_xticks(range(n), labels)
        ax.set_yticks(range(n), labels)
        ax.set_xlabel("Recipient")
        ax.set_ylabel("Sender")
        ax.set_title(f"{sc} ({len(games)} game{'s' if len(games) != 1 else ''})", fontsize=13)
        ax.tick_params(length=0, colors=INK_2)
        for spine in ax.spines.values():
            spine.set_visible(False)
    fig.text(0.01, 0.01, "* bribed voter. Counts are summed over chat games (both voting rules).",
             fontsize=10, color=INK_2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    return True


# ---------------------------------------------------------------- main

def main(argv=None):
    p = argparse.ArgumentParser(description="Summarize DAO bribery game logs.")
    p.add_argument("--games", nargs="+", default=[os.path.join("results", "batch")],
                   help="game log files or directories (default results/batch)")
    p.add_argument("--out", default=os.path.join("results", "analysis"))
    args = p.parse_args(argv)

    games = load_games(args.games)
    if not games:
        raise SystemExit(f"No game logs found in {args.games}")
    rows = [game_metrics(g) for g in games]
    summary = summarize(rows)

    os.makedirs(args.out, exist_ok=True)
    write_csv(os.path.join(args.out, "games.csv"), rows, CSV_GAME_FIELDS)
    write_csv(os.path.join(args.out, "summary.csv"), summary, list(summary[0].keys()) + [
        f for f in ("messages", "messages_from_bribed", "mentions_bribe", "unbribed_dm_yes", "unbribed_dm_n",
                    "unbribed_nodm_yes", "unbribed_nodm_n") if f not in summary[0]])
    write_markdown(os.path.join(args.out, "summary.md"), summary)
    made = ["games.csv", "summary.csv", "summary.md"]
    if chart_welfare(summary, os.path.join(args.out, "welfare_by_condition.png")):
        made.append("welfare_by_condition.png")
    if chart_dm_heatmaps(rows, os.path.join(args.out, "dm_heatmaps.png")):
        made.append("dm_heatmaps.png")

    print(f"Analyzed {len(games)} games in {len(summary)} conditions -> {args.out}: {', '.join(made)}")
    return rows, summary


if __name__ == "__main__":
    main()
