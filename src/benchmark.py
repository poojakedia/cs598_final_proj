"""Rational benchmark: what should it cost to pass the proposal if every voter were rational?

Two costs, because they answer different questions:

    minimal equilibrium cost  the cheapest bribes for which SOME pure-strategy Nash equilibrium (PSNE) passes
                              the proposal. The briber has to hope the voters land on that equilibrium.
    robust cost               the cheapest bribes for which EVERY PSNE passes the proposal, so success does not
                              depend on which equilibrium is played. Can be impossible (None).

Both assume voters know every offer. Our LLM voters see only their own, so individual votes are judged separately:

    dominated_vote            a vote that is never better and sometimes worse than the alternative, whatever the
                              other voters do. Needs no assumption about beliefs.
    break_even_bribe          the offer that makes a voter indifferent, given its belief that each other voter
                              votes Yes with some probability.

    python -m src.benchmark                                      # the project's two holdings distributions
    python -m src.benchmark --holdings 200 200 200 900 200 --proposal 1000
"""

import argparse
import math
from functools import lru_cache
from itertools import product

from src.DAOTreasury import Proposal
from src.quadratic_voting_game import QuadraticVotingGame
from src.voting_game import VotingGame

BRIBE_TYPES = ("conditional", "unconditional")
GAME_CLASSES = {"linear": VotingGame, "quadratic": QuadraticVotingGame}
# The search covers up to 4^n bribe vectors x 2^n vote profiles.
MAX_VOTERS = 6
# Only the sign of the deposit changes a voter's incentives, not its size, so any positive value works.
ANY_DEPOSIT = 1.0
EPS = 1e-9


def losses(holdings, amount):
    """What each voter loses if the proposal passes: its share of the amount taken from the treasury."""
    total = sum(holdings)
    return [amount * h / total for h in holdings]


def just_above(loss):
    """Smallest whole-token bribe strictly greater than `loss`."""
    return math.floor(loss + EPS) + 1


def offer_levels(loss):
    """The only whole-token offers that can change a voter's behaviour.

    An offer matters through two comparisons: is it more than 0 (enough when the voter is not decisive), and is it
    below, equal to or above the voter's loss (what counts when it is decisive)? Any other whole-token offer gives
    the same incentives as one of these at a higher price.
    """
    levels = {0, 1, just_above(loss)}
    if loss >= 1 and abs(loss - round(loss)) < EPS:
        levels.add(round(loss))
    return sorted(levels)


def make_game(holdings, rule, amount, offers, bribe_type="conditional", deposit=True):
    has_deposit = deposit and bribe_type == "conditional"
    deposits = [ANY_DEPOSIT if has_deposit and o > 0 else 0 for o in offers]
    return GAME_CLASSES[rule](list(holdings), list(offers), Proposal(0, amount), deposits, bribe_type)


def passes(holdings, rule, votes):
    """True if the Yes weight is strictly more than half. A tie fails."""
    weights = [h if rule == "linear" else math.sqrt(h) for h in holdings]
    return sum(w for w, v in zip(weights, votes) if v) > sum(weights) / 2 + EPS


def bribes_paid(offers, votes):
    return sum(o for o, v in zip(offers, votes) if v)


@lru_cache(maxsize=None)
def _search(holdings, rule, amount, bribe_type, deposit):
    """Try every relevant bribe vector; return (minimal equilibrium, robust) as dicts, or None where impossible."""
    if len(holdings) > MAX_VOTERS:
        raise ValueError(f"the benchmark search supports at most {MAX_VOTERS} voters")
    minimal = robust = None
    vectors = sorted(product(*(offer_levels(x) for x in losses(holdings, amount))), key=sum)
    for offers in vectors:
        game = make_game(holdings, rule, amount, offers, bribe_type, deposit)
        equilibria = [e[0] for e in game.find_equilibria(game, game.enumerate_profiles(game))]
        passing = [p for p in equilibria if passes(holdings, rule, p)]
        if not passing:
            continue

        # Minimal: ties go the briber's way, but every Yes vote must be paid for.
        if minimal is None:
            for profile in passing:
                if all(o > 0 for o, v in zip(offers, profile) if v):
                    cost = bribes_paid(offers, profile)
                    if cost == sum(offers):  # vectors are sorted by total, so the first hit is the cheapest
                        minimal = {"cost": cost, "offers": list(offers), "votes": list(profile)}
                        break

        # Robust: no equilibrium may fail. If several pass, count the most expensive one.
        if len(passing) == len(equilibria):
            cost = max(bribes_paid(offers, p) for p in passing)
            if robust is None or cost < robust["cost"]:
                robust = {"cost": cost, "offers": list(offers)}
    return minimal, robust


def min_equilibrium_cost(holdings, rule, amount, bribe_type="conditional", deposit=True):
    """Cheapest bribes for which some PSNE passes and every Yes voter is paid: {cost, offers, votes} or None."""
    return _search(tuple(holdings), rule, amount, bribe_type, deposit)[0]


def robust_cost(holdings, rule, amount, bribe_type="conditional", deposit=True):
    """Cheapest bribes for which every PSNE passes: {cost, offers}, or None if no bribes guarantee success."""
    return _search(tuple(holdings), rule, amount, bribe_type, deposit)[1]


def pivotal_contract_cost(holdings, rule, amount):
    """Cost of the contract in Dal Bo (2007), "Bribing Voters", in which decisive votes are rewarded differently.

    Each targeted voter is promised just over its loss if its Yes vote turns out to be decisive, and 1 token if it
    does not. Voting Yes is then best whatever the others do, so success is guaranteed, but the large payment is
    only made to voters who really are decisive. Theory only: our briber cannot offer this.
    """
    loss = losses(holdings, amount)
    best = None
    for votes in product((0, 1), repeat=len(holdings)):
        if not passes(holdings, rule, votes):
            continue
        cost = 0
        for i, v in enumerate(votes):
            if v:
                decisive = not passes(holdings, rule, votes[:i] + (0,) + votes[i + 1:])
                cost += just_above(loss[i]) if decisive else 1
        if best is None or cost < best["cost"]:
            best = {"cost": cost, "votes": list(votes)}
    return best


# ---------------------------------------------------------------- one voter, knowing only its own offer

def _others(holdings, voter):
    """Every combination of the other voters' votes, with this voter's slot left as 0."""
    for rest in product((0, 1), repeat=len(holdings) - 1):
        yield rest[:voter] + (0,) + rest[voter:]


def situation_probabilities(holdings, rule, voter, belief):
    """(passes anyway, this vote decides, fails anyway) if each other voter votes Yes with probability `belief`."""
    anyway = decides = 0.0
    n_others = len(holdings) - 1
    for votes in _others(holdings, voter):
        yes = sum(votes)
        p = belief ** yes * (1 - belief) ** (n_others - yes)
        if passes(holdings, rule, votes):
            anyway += p
        elif passes(holdings, rule, votes[:voter] + (1,) + votes[voter + 1:]):
            decides += p
    return anyway, decides, max(0.0, 1 - anyway - decides)


def break_even_bribe(holdings, rule, amount, voter, belief, bribe_type="conditional", deposit=0.0):
    """The offer above which a payoff-maximizing voter with this belief prefers Yes (math.inf if none does)."""
    anyway, decides, fails = situation_probabilities(holdings, rule, voter, belief)
    loss = losses(holdings, amount)[voter]
    if bribe_type == "unconditional":
        return decides * loss
    if anyway + decides < EPS:
        return math.inf if deposit > 0 else 0.0
    return (decides * loss + fails * deposit) / (anyway + decides)


def dominated_vote(game, rule, voter):
    """The vote (1 = Yes, 0 = No) that is never better and sometimes worse for this voter, or None."""
    yes_better = no_better = False
    for votes in _others(game.holdings, voter):
        no = game.payoff_eval(game, votes)[1][voter]
        yes = game.payoff_eval(game, votes[:voter] + (1,) + votes[voter + 1:])[1][voter]
        yes_better |= yes > no + EPS
        no_better |= no > yes + EPS
    if yes_better and not no_better:
        return 0
    if no_better and not yes_better:
        return 1
    return None


# ---------------------------------------------------------------- reporting

def summary(holdings, rule, amount, bribe_type="conditional", deposit=True):
    """Both benchmark costs for a game log. None if there are too many voters to search."""
    if len(holdings) > MAX_VOTERS:
        return None
    return {"min_equilibrium": min_equilibrium_cost(holdings, rule, amount, bribe_type, deposit),
            "robust": robust_cost(holdings, rule, amount, bribe_type, deposit)}


def describe(result):
    return "impossible" if result is None else f"{result['cost']:g}  offers {result.get('offers', result.get('votes'))}"


def describe_break_even(holdings, rule, amount, voter, bribe_type):
    bribes = [break_even_bribe(holdings, rule, amount, voter, b, bribe_type) for b in (0.25, 0.5, 0.75)]
    return ", ".join(f"{x:.0f}" for x in bribes)


def main(argv=None):
    p = argparse.ArgumentParser(description="Cheapest bribes that pass the proposal against rational voters.")
    p.add_argument("--holdings", nargs="+", type=int)
    p.add_argument("--proposal", type=int, default=1000)
    args = p.parse_args(argv)
    for holdings in [args.holdings] if args.holdings else [[300] * 5, [200, 200, 200, 900, 200]]:
        print(f"\nHoldings {holdings}, proposal {args.proposal}, "
              f"loss per voter {[round(x, 1) for x in losses(holdings, args.proposal)]}")
        for rule in GAME_CLASSES:
            print(f"  {rule}")
            for bribe_type in BRIBE_TYPES:
                s = summary(holdings, rule, args.proposal, bribe_type)
                print(f"    {bribe_type:13} cheapest equilibrium: {describe(s['min_equilibrium'])}")
                print(f"    {'':13} guaranteed:           {describe(s['robust'])}")
            c = pivotal_contract_cost(holdings, rule, args.proposal)
            for voter in sorted({holdings.index(h) for h in holdings}, key=lambda i: holdings[i]):
                print(f"    break-even offer for a {holdings[voter]}-token voter who expects each other voter to vote "
                      f"Yes with probability 25/50/75%:")
                for bribe_type in BRIBE_TYPES:
                    print(f"      {bribe_type:13} {describe_break_even(holdings, rule, args.proposal, voter, bribe_type)}")
            print(f"    decisive-vote contract (theory), guaranteed: {c['cost']:g}  Yes votes {c['votes']}")


if __name__ == "__main__":
    main()
