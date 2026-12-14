"""Offline tests for the rational benchmark, the benchmark-based briber, seeds and sharding."""

import hashlib
import math
from itertools import product

import pytest

from experiments import analyze, run_batch
from src import Connect, benchmark
from src.Agent import VoterAgent
from src.Briber import BriberAgent, parse_offer_level
from src.DAOTreasury import Proposal
from tests.test_smoke import make_fake_llm, run_game

EQUAL, WHALE = [300] * 5, [200, 200, 200, 900, 200]


# ---------------------------------------------------------------- benchmark costs

@pytest.mark.parametrize("holdings, rule, cheapest, conditional, unconditional", [
    (EQUAL, "linear", 4, None, 603),
    (EQUAL, "quadratic", 4, None, 603),
    (WHALE, "linear", 530, 530, 530),
    (WHALE, "quadratic", 5, None, 472),
])
def test_benchmark_table(holdings, rule, cheapest, conditional, unconditional):
    for bribe_type, robust in (("conditional", conditional), ("unconditional", unconditional)):
        assert benchmark.min_equilibrium_cost(holdings, rule, 1000, bribe_type)["cost"] == cheapest
        result = benchmark.robust_cost(holdings, rule, 1000, bribe_type)
        assert (result and result["cost"]) == robust


@pytest.mark.parametrize("rule", ["linear", "quadratic"])
@pytest.mark.parametrize("bribe_type, deposit", [("conditional", True), ("conditional", False),
                                                 ("unconditional", False)])
@pytest.mark.parametrize("holdings, amount", [((1, 2, 3), 12), ((1, 1, 1), 7), ((1, 1, 4), 9)])
def test_search_matches_every_whole_token_bribe(holdings, amount, rule, bribe_type, deposit):
    """The search only tries a few offers per voter; check it against trying them all."""
    top = max(benchmark.just_above(x) for x in benchmark.losses(holdings, amount)) + 1
    cheapest = robust = math.inf
    for offers in product(range(top + 1), repeat=3):
        game = benchmark.make_game(holdings, rule, amount, offers, bribe_type, deposit)
        equilibria = [e[0] for e in game.find_equilibria(game, game.enumerate_profiles(game))]
        passing = [p for p in equilibria if benchmark.passes(holdings, rule, p)]
        for p in passing:
            if all(o > 0 for o, v in zip(offers, p) if v):
                cheapest = min(cheapest, benchmark.bribes_paid(offers, p))
        if passing and len(passing) == len(equilibria):
            robust = min(robust, max(benchmark.bribes_paid(offers, p) for p in passing))

    minimal = benchmark.min_equilibrium_cost(holdings, rule, amount, bribe_type, deposit)
    assert (minimal["cost"] if minimal else math.inf) == cheapest
    guaranteed = benchmark.robust_cost(holdings, rule, amount, bribe_type, deposit)
    assert (guaranteed["cost"] if guaranteed else math.inf) == robust


def test_decisive_vote_contract_is_cheap_but_guaranteed():
    assert benchmark.pivotal_contract_cost(EQUAL, "linear", 1000)["cost"] == 4
    assert benchmark.pivotal_contract_cost(WHALE, "quadratic", 1000)["cost"] == 5
    assert benchmark.pivotal_contract_cost(WHALE, "linear", 1000)["cost"] == 530


@pytest.mark.parametrize("rule", ["linear", "quadratic"])
def test_ties_fail(rule):
    holdings = [300, 300, 300, 300]
    assert not benchmark.passes(holdings, rule, [1, 1, 0, 0])
    game = benchmark.make_game(holdings, rule, 1000, [0] * 4)
    assert game.payoff_eval(game, [1, 1, 0, 0])[1] == [0, 0, 0, 0]  # failed, so nobody loses anything


# ---------------------------------------------------------------- judging one voter

def test_break_even_bribe_depends_on_contract():
    # 5 equal voters, others vote Yes with probability 1/2: passes anyway 5/16, decisive 6/16, fails anyway 5/16.
    assert benchmark.situation_probabilities(EQUAL, "linear", 0, 0.5) == pytest.approx((5 / 16, 6 / 16, 5 / 16))
    assert benchmark.break_even_bribe(EQUAL, "linear", 1000, 0, 0.5) == pytest.approx(200 * 6 / 11)
    assert benchmark.break_even_bribe(EQUAL, "linear", 1000, 0, 0.5, "unconditional") == pytest.approx(75)
    # The linear whale always decides, so it needs its whole loss whatever it believes.
    assert benchmark.break_even_bribe(WHALE, "linear", 1000, 3, 0.1) == pytest.approx(1000 * 900 / 1700)


def test_dominated_votes():
    def dominated(holdings, rule, offers, voter, **kw):
        return benchmark.dominated_vote(benchmark.make_game(holdings, rule, 1000, offers, **kw), rule, voter)

    assert dominated(EQUAL, "linear", [200] * 5, 0, deposit=False) == 0  # control: No is never better than Yes
    assert dominated(EQUAL, "linear", [240] * 5, 0) is None               # with a deposit, No is best if it fails
    assert dominated(EQUAL, "linear", [0] * 5, 0) == 1                    # unbribed: Yes is never better
    assert dominated(WHALE, "linear", [0, 0, 0, 600, 0], 3) == 0
    assert dominated(WHALE, "linear", [0, 0, 0, 600, 0], 0) is None       # small holders never matter here


# ---------------------------------------------------------------- unconditional bribes and prompts

def test_unconditional_bribe_is_paid_on_failure():
    for rule in ("linear", "quadratic"):
        game = benchmark.make_game(EQUAL, rule, 1000, [50, 50, 0, 0, 0], "unconditional")
        _, payoffs, briber = game.payoff_eval(game, (1, 1, 0, 0, 0))
        assert payoffs == [50, 50, 0, 0, 0] and briber == -100
        _, payoffs, briber = game.payoff_eval(game, (1, 1, 1, 0, 0))
        assert payoffs == pytest.approx([-150, -150, -200, -200, -200]) and briber == 900


def prompt_for(voter, rule, bribe_type="conditional"):
    briber, proposal = BriberAgent("targeted", bribe_type=bribe_type), Proposal(0, 1000)
    offers = briber.generate_offers(WHALE, proposal, rule)
    game = benchmark.GAME_CLASSES[rule](WHALE, offers, proposal, briber.generate_deposit(WHALE, offers), bribe_type)
    return VoterAgent(WHALE[voter], voter).build_game_info(game, rule)


@pytest.mark.parametrize("rule, voter, digest", [
    ("linear", 0, "824bde4222d99143"), ("linear", 3, "fc1fa9a54d3d13ab"),
    ("quadratic", 0, "c13f27b033eaf356"), ("quadratic", 3, "f4a92a99621f0dca"),
])
def test_conditional_prompt_is_unchanged(rule, voter, digest):
    """Fingerprints taken before unconditional bribes were added, so old and new games stay comparable.
    If you change the prompt on purpose, update these and do not pool the new games with the old ones."""
    assert hashlib.sha256(prompt_for(voter, rule).encode()).hexdigest()[:16] == digest


def test_unconditional_prompt():
    text = prompt_for(3, "linear", "unconditional")
    assert "whether or not the proposal passes" in text and "only if" not in text
    assert "Yes + FAIL: 635.29" in text


# ---------------------------------------------------------------- briber

def offers(mode, holdings, rule, level=None, bribe_type="conditional"):
    return BriberAgent(mode, offer_level=level, bribe_type=bribe_type).generate_offers(
        holdings, Proposal(0, 1000), rule)


def test_benchmark_briber_modes():
    assert offers("equal", EQUAL, "linear", 0.5) == [100] * 5
    assert offers("equal", EQUAL, "linear", "min") == [1] * 5
    assert offers("whale", WHALE, "quadratic") == [0, 0, 0, 530, 0]
    assert offers("topk", EQUAL, "linear") == [201, 201, 201, 0, 0]
    assert offers("topk", WHALE, "linear") == [0, 0, 0, 530, 0]
    assert offers("topk", WHALE, "quadratic") == [118, 0, 0, 530, 0]  # the whale alone is not enough here
    assert offers("cheapest", WHALE, "quadratic") == [1] * 5
    assert offers("cheapest", WHALE, "quadratic", "full", "unconditional") == [118, 118, 118, 0, 118]
    with pytest.raises(ValueError, match="guarantee"):
        offers("cheapest", WHALE, "quadratic", "full")


def test_offer_level_validation():
    assert parse_offer_level("min") == "min" and parse_offer_level("0.25") == 0.25
    for bad in ("0", "-1", "nan", "inf", "big"):
        with pytest.raises(ValueError):
            parse_offer_level(bad)
    with pytest.raises(ValueError):
        BriberAgent("targeted", offer_level="min")
    with pytest.raises(ValueError):
        BriberAgent("cheapest", offer_level=0.5)


def test_game_log_records_benchmark(tmp_path, monkeypatch):
    _, saved = run_game(tmp_path, monkeypatch, make_fake_llm(), "--briber", "cheapest", "--offer-level", "full",
                        "--bribe-type", "unconditional", "--rule", "quadratic", "--no-chat", "--seed", "7")
    assert saved["config"]["seed"] == 7 and saved["config"]["bribe_type"] == "unconditional"
    assert saved["config"]["offer_level"] == "full" and saved["config"]["deposit"] is False
    assert saved["benchmark"]["robust"]["cost"] == 472
    assert saved["result"]["deposits"] == [0] * 5


# ---------------------------------------------------------------- seeds, sharding, statistics

def test_every_call_gets_its_own_repeatable_seed(monkeypatch):
    sent = []

    class Response:
        def raise_for_status(self): pass
        def json(self): return {"message": {"content": "{}", "thinking": ""}}

    monkeypatch.setattr(Connect.requests, "post",
                        lambda url, json, timeout: sent.append(json["options"].get("seed")) or Response())

    def seeds(seed, n=10):
        sent.clear()
        Connect.configure(seed=seed)
        for _ in range(n):
            Connect.send_request([])
        return list(sent)

    try:
        first = seeds(1)
        assert len(set(first)) == 10 and first == seeds(1) and first != seeds(2)
        assert seeds(None) == [None] * 10  # no seed sent, as before
    finally:
        Connect.configure(seed=None)


@pytest.mark.parametrize("total", [1, 3, 4])
def test_shards_cover_every_game_once(total):
    chat_modes = [False, True]
    original = run_batch.plan_games(list(run_batch.SCENARIOS), list(run_batch.RULES), chat_modes, 8, "out")
    for games in (original, run_batch.plan_grid("benchmark", 8, "out"), run_batch.plan_grid("acceptance", 8, "out")):
        shards = [run_batch.order_and_shard(games, (i, total)) for i in range(1, total + 1)]
        paths = [g["path"] for s in shards for g in s]
        assert sorted(paths) == sorted(g["path"] for g in games) and len(set(paths)) == len(paths)
        assert len({run_batch.game_seed(1, g) for g in games}) == len(games)
        # Every shard sees every condition, so no shard is all slow chat games.
        if total > 1:
            assert len({(g["scenario"], g["rule"], g["chat"]) for g in shards[0]}) == len(games) / 8


def test_new_grids_run_and_analyze(tmp_path, monkeypatch):
    monkeypatch.setattr(Connect, "send_request", make_fake_llm(vote="Yes"))
    for grid, count in (("benchmark", 8), ("acceptance", 10)):
        out = tmp_path / grid
        done = run_batch.main(["--grid", grid, "--outdir", str(out), "--reps", "2", "--seed-base", "1"])
        assert len(done) == 2 * count
        rows, summary = analyze.main(["--games", str(out), "--out", str(tmp_path / f"{grid}_analysis")])
        assert len(summary) == count and all(s["games"] == 2 for s in summary)


def test_batch_reruns_games_when_no_voter_answered(tmp_path, monkeypatch):
    args = ["--scenarios", "whale", "--rules", "linear", "--chat", "off", "--outdir", str(tmp_path)]
    monkeypatch.setattr(Connect, "send_request", lambda *a, **k: None)  # what a dead server looks like
    assert run_batch.main(args) == []
    monkeypatch.setattr(Connect, "send_request", make_fake_llm())
    assert len(run_batch.main(args)) == 1


def test_intervals():
    assert analyze.wilson(0, 30) == pytest.approx((0, 0.1135), abs=1e-3)
    assert analyze.wilson(15, 30) == pytest.approx((0.3315, 0.6685), abs=1e-3)
    # All games alike: treated as 10 observations, not 50.
    assert analyze.game_bootstrap([(5, 5)] * 10) == pytest.approx(analyze.wilson(10, 10))
    low, high = analyze.game_bootstrap([(5, 5)] * 5 + [(0, 5)] * 5)
    assert low < 0.35 and high > 0.65  # far wider than 25/50 independent votes would suggest
