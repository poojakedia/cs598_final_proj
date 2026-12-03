"""Offline tests for the batch runner and the analysis script (fake LLM, no Ollama)."""

import csv
import os

import pytest

from experiments import analyze, run_batch
from src import Connect
from tests.test_smoke import make_fake_llm

PILOT = os.path.join("results", "game_20261203_005130.json")


def test_dry_run_plans_full_grid(tmp_path):
    games = run_batch.plan_games(list(run_batch.SCENARIOS), list(run_batch.RULES), [False, True], 1, str(tmp_path))
    assert len(games) == 12
    assert len({g["path"] for g in games}) == 12
    assert run_batch.main(["--outdir", str(tmp_path), "--dry-run"]) == []
    assert not any(tmp_path.iterdir())  # dry run writes nothing


def test_batch_runs_resumes_and_analyzes(tmp_path, monkeypatch):
    monkeypatch.setattr(Connect, "send_request", make_fake_llm(vote="Yes"))
    batch_dir, out_dir = tmp_path / "batch", tmp_path / "analysis"

    done = run_batch.main(["--outdir", str(batch_dir), "--rounds", "1"])
    assert len(done) == 12
    assert run_batch.main(["--outdir", str(batch_dir), "--rounds", "1"]) == []  # everything skipped on rerun

    rows, summary = analyze.main(["--games", str(batch_dir), "--out", str(out_dir)])
    assert len(rows) == 12 and len(summary) == 12
    assert {r["scenario"] for r in rows} == {"control", "whale", "top3"}
    for name in ("games.csv", "summary.csv", "summary.md", "welfare_by_condition.png", "dm_heatmaps.png"):
        assert (out_dir / name).stat().st_size > 0, name

    md = (out_dir / "summary.md").read_text(encoding="utf-8")
    assert "| linear | no chat |" in md and "| quadratic | chat |" in md
    with open(out_dir / "games.csv", encoding="utf-8") as f:
        assert len(list(csv.DictReader(f))) == 12


@pytest.mark.skipif(not os.path.exists(PILOT), reason="pilot log not present")
def test_pilot_metrics():
    (row,) = [analyze.game_metrics(g) for g in analyze.load_games([PILOT])]
    assert row["scenario"] == "whale" and row["rule"] == "quadratic" and row["chat"]
    assert row["profile"] == "N Y N Y N" and row["passed"] and not row["psne"]
    # Only Agent 2 regrets its vote: switching to No would fail the proposal (0 instead of -117.65).
    assert row["total_regret"] == pytest.approx(1000 * 200 / 1700, abs=0.01)
    assert row["messages"] == 2 and row["messages_from_bribed"] == 2
    assert row["unbribed_dm_yes"] == 1 and row["unbribed_dm_n"] == 2  # Agents 1 and 2 got DMs; Agent 2 said Yes
    assert row["briber_payoff"] == pytest.approx(364.71, abs=0.01)
