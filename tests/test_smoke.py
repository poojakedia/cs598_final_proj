"""Offline tests: the LLM is replaced by a fake send_request, so no Ollama server is needed.

Run with:  python -m pytest tests
"""

import json

import pytest

from src import Connect
from src.Briber import BRIBER_MODES, BriberAgent
from src.DAOTreasury import Proposal
from src.dm_channel import NO_MESSAGE
from src.main import main
from src.quadratic_voting_game import QuadraticVotingGame
from src.voting_game import VotingGame

WHALE = [200, 200, 200, 900, 200]


def make_fake_llm(vote="Yes", dm_recipient_index=0, dm_valid=True):
    """Fake Connect.send_request: canned analysis, votes and DMs shaped by the requested schema."""
    calls = []

    def fake(messages, max_tokens=1024, temperature=None, stream=False, json_mode=False, think=True,
             schema=Connect.VoteResponseSchema):
        calls.append({"messages": messages, "schema": schema, "json_mode": json_mode})
        if not json_mode:
            return "fake analysis"
        props = schema.model_json_schema()["properties"]
        if "recipient" in props:
            if not dm_valid:
                return {"recipient": "Agent 99", "message": "bogus"}  # fails validation -> silent
            options = props["recipient"]["enum"]
            sender = messages[0]["content"].split("You are ")[-1].split(".")[0]
            round_num = messages[-1]["content"].split("MESSAGING ROUND ")[1].split(" ")[0]
            return {"private_reasoning": "thinking", "recipient": options[dm_recipient_index],
                    "message": f"hello from {sender} in round {round_num}"}
        return {"vote": vote, "reason": "fake reason"}

    fake.calls = calls
    return fake


def run_game(tmp_path, monkeypatch, fake, *extra):
    monkeypatch.setattr(Connect, "send_request", fake)
    out = tmp_path / "game.json"
    record = main(["--proposal", "1000", "--holdings", *map(str, WHALE), "--out", str(out), *extra])
    saved = json.loads(out.read_text())
    return record, saved


@pytest.mark.parametrize("rule", ["linear", "quadratic"])
@pytest.mark.parametrize("briber", BRIBER_MODES)
@pytest.mark.parametrize("chat", [True, False])
def test_full_game_runs(tmp_path, monkeypatch, rule, briber, chat):
    rounds = 2
    record, saved = run_game(tmp_path, monkeypatch, make_fake_llm(), "--briber", briber, "--rule", rule,
                             "--chat" if chat else "--no-chat", "--rounds", str(rounds))
    r = saved["result"]
    assert r["voting_profile"] == ["Yes"] * 5
    assert r["invalid_votes"] == []
    assert saved["passed"] is True  # all-Yes passes under both rules
    if chat:
        assert len(r["dm_log"]) == 5 * rounds
        for e in r["dm_log"]:
            assert e["recipient"] != e["sender"]
            assert e["recipient"] in {f"Agent {i}" for i in range(1, 6)} | {NO_MESSAGE}
        assert sum(map(sum, r["dm_counts"])) == 5 * rounds
        assert saved["config"]["num_ctx"] == 8192
    else:
        assert r["dm_log"] == [] and r["dm_counts"] is None


def test_dao_outcome_matches_game_payoff_rule(tmp_path, monkeypatch):
    # Only the whale votes Yes: passes under linear (900/1700 > 50%) but fails under quadratic (30 < 43.3).
    def fake(messages, json_mode=False, schema=Connect.VoteResponseSchema, **kw):
        if not json_mode:
            return "fake analysis"
        is_whale = "Your holdings: 900" in messages[1]["content"]
        return {"vote": "Yes" if is_whale else "No", "reason": "r"}

    _, linear = run_game(tmp_path, monkeypatch, fake, "--briber", "targeted", "--rule", "linear", "--no-chat")
    _, quad = run_game(tmp_path, monkeypatch, fake, "--briber", "targeted", "--rule", "quadratic", "--no-chat")
    assert linear["result"]["numeric_profile"] == [0, 0, 0, 1, 0]
    assert linear["passed"] is True
    assert quad["passed"] is False


def test_deck_whale_equilibria():
    # Matches the presentation's table: whale-only Yes is a PSNE under linear, NOT under quadratic.
    proposal = Proposal(0, 1000)
    briber = BriberAgent("targeted")
    offers = briber.generate_offers(WHALE, proposal)
    deposits = briber.generate_deposit(WHALE, offers)
    for game_class, expected in [(VotingGame, True), (QuadraticVotingGame, False)]:
        game = game_class(WHALE, offers, proposal, deposits)
        eq = [list(e[0]) for e in game.find_equilibria(game, game.enumerate_profiles(game))]
        assert ([0, 0, 0, 1, 0] in eq) is expected, game_class.__name__


def test_dms_are_private_and_simultaneous(monkeypatch):
    from src.Agent import VoterAgent
    from src.dm_channel import DMChannel

    fake = make_fake_llm(dm_recipient_index=0)  # everyone messages their first option
    monkeypatch.setattr(Connect, "send_request", fake)
    voters = [VoterAgent(h, i) for i, h in enumerate(WHALE)]
    proposal = Proposal(0, 1000)
    offers = BriberAgent("simple").generate_offers(WHALE, proposal)
    game = VotingGame(WHALE, offers, proposal, [10] * 5)
    channel = DMChannel(voters, game, "linear", rounds=2)
    channel.run()

    for e in channel.log:
        if e["recipient"] == NO_MESSAGE:
            continue
        for agent in channel.agents:
            seen = any(e["message"] in m["content"] for m in agent.messages[1:])
            # Only the sender (own JSON) and the recipient (inbox) may ever see a message.
            assert seen == (agent.name in (e["sender"], e["recipient"]) and
                            (agent.name == e["sender"] or e["round"] < channel.rounds)), (e, agent.name)

    # Simultaneity: round-1 prompts never contain any round-1 message.
    for agent in channel.agents:
        round1_prompt = agent.messages[1]["content"]
        assert "hello from" not in round1_prompt

    # The vote-time history includes final-round messages too, and never private reasoning.
    hist = channel.history_for(1)  # Agent 2 is Agent 1's first option, so it receives messages
    assert "Agent 1 -> You" in hist and "thinking" not in hist


def test_llm_failures_degrade_gracefully(tmp_path, monkeypatch):
    fake = make_fake_llm(vote="maybe", dm_valid=False)
    _, saved = run_game(tmp_path, monkeypatch, fake, "--briber", "simple", "--rule", "linear", "--chat",
                        "--rounds", "1")
    r = saved["result"]
    assert all(e["recipient"] == NO_MESSAGE and e.get("error") for e in r["dm_log"])
    assert r["voting_profile"] == [None] * 5 and r["invalid_votes"] == [1, 2, 3, 4, 5]
    assert r["numeric_profile"] == [0] * 5 and saved["passed"] is False


def test_vote_case_is_normalized(tmp_path, monkeypatch):
    _, saved = run_game(tmp_path, monkeypatch, make_fake_llm(vote="YES"), "--briber", "simple",
                        "--rule", "linear", "--no-chat")
    assert saved["result"]["voting_profile"] == ["Yes"] * 5


def test_unknown_briber_mode_rejected():
    with pytest.raises(ValueError):
        BriberAgent("Aggressive")


def test_variable_number_of_voters():
    holdings = [100, 200, 300]
    proposal = Proposal(0, 600)
    game = VotingGame(holdings, [0, 0, 0], proposal, [0, 0, 0])
    assert len(game.enumerate_profiles(game)) == 2 ** 3


def test_literal_pass_message_is_treated_as_silence(monkeypatch):
    """Regression: the model once sent the message "PASS" (meaning skip) to other voters, who read it as
    "pass the proposal". Content-free messages must never be delivered."""
    from src.Agent import VoterAgent
    from src.dm_channel import DMChannel

    def fake(messages, json_mode=False, schema=Connect.VoteResponseSchema, **kw):
        options = schema.model_json_schema()["properties"]["recipient"]["enum"]
        assert "PASS" not in options and NO_MESSAGE in options  # the ambiguous sentinel is gone
        return {"private_reasoning": "skip", "recipient": options[0], "message": " PASS. "}

    monkeypatch.setattr(Connect, "send_request", fake)
    voters = [VoterAgent(h, i) for i, h in enumerate(WHALE)]
    proposal = Proposal(0, 1000)
    game = VotingGame(WHALE, [0] * 5, proposal, [0] * 5)
    channel = DMChannel(voters, game, "linear", rounds=2)
    channel.run()
    assert all(e["recipient"] == NO_MESSAGE and e["message"] == "" for e in channel.log)
    assert sum(map(sum, channel.counts)) == 0
    assert all("PASS" not in m["content"] for a in channel.agents for m in a.messages if m["role"] == "user")
