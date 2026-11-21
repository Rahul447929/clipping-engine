"""The clipper agent's tools: claiming, clipping, recording pending clips and handling failures."""

from __future__ import annotations

import json
import subprocess

import pytest

from agents import db
from clipper import agent, pipeline, render
from tests.test_agents_db import approved_source

SRT = """1
00:00:01,000 --> 00:00:04,000
We used to think life needed the Goldilocks zone.

2
00:00:04,000 --> 00:00:08,000
Then we found an ocean under the ice of Europa.

3
00:00:08,000 --> 00:00:12,000
It's kind of like the original ocean world.
"""


def make_run(folder, captions):
    """A finished run folder like clip_from_link writes, with one clip."""
    clip_dir = folder / "clip_01"
    clip_dir.mkdir(parents=True)
    card = {"rank": 1, "best_total": 73.1, "totals": {"youtube": 73.1, "instagram": 71.8}, "route": ["youtube", "instagram"]}
    (clip_dir / "judge.json").write_text(
        json.dumps({"niche": "science_space", "approval_status": "pending", "assigned_channel": None, **card})
    )
    (clip_dir / "post.json").write_text(
        json.dumps({"youtube": {"title": "Why Europa broke the rule"}, "instagram": {"caption": "Ocean worlds."}})
    )
    edit = {
        "niche": "science_space",
        "format": "multi_speaker_seated",
        "genre": "education_science",
        "story": {"frame": "myth_bust", "beats": [], "takeaway": None},
        "motion": {"text": "rise"},
        "clip": {"start_line": 1, "end_line": 3, "drop_lines": [2], "hook_card": "THE GOLDILOCKS ZONE | WAS TOO SMALL"},
        "timeline": {"segments": [{"src_start": 1.0, "src_end": 4.0}, {"src_start": 8.0, "src_end": 12.0}]},
        "output": {"duration_s": 7.0},
    }
    (clip_dir / "edit.json").write_text(json.dumps(edit))
    summary = {
        "seconds": 300,
        "lines_source": str(captions),
        "first_set": [{"id": f"c{i}"} for i in range(12)],
        "judge": {"cards": {"c1": {}, "c2": {}}},
        "clips": [{"folder": "clip_01", "rank": 1}],
    }
    (folder / "run.json").write_text(json.dumps(summary))
    return folder


@pytest.fixture()
def setup(tmp_path):
    database = db.LocalDB()
    source = approved_source(database, niche="science_space")
    job = db.queue_job(database, "clip", source["id"])
    captions = tmp_path / "talk.srt"
    captions.write_text(SRT)
    return database, source, job, make_run(tmp_path / "run", captions)


def test_claim_returns_the_source_or_skips_unapproved(setup):
    database, source, job, _ = setup
    out = agent.cmd_claim(database)
    assert out["job"]["id"] == job["id"] and out["source"]["id"] == source["id"]
    held = database.insert("sources", [{"url": "u2", "platform": "other", "platform_video_id": "p2", "title": "held"}])[0]
    db.queue_job(database, "clip", held["id"])
    skipped = agent.cmd_claim(database)
    assert "rights_status is 'pending'" in skipped["skipped"]
    assert db.get_row(database, "jobs", skipped["job"])["status"] == "failed"
    assert agent.cmd_claim(database) == {"job": None, "message": "the queue is empty"}


def test_clip_records_pending_clips_and_finishes_the_job(setup):
    database, source, job, run_dir = setup
    agent.cmd_claim(database)
    out = agent.cmd_clip(database, job["id"], replay=str(run_dir))
    assert out["ok"] and out["clips"] == 1 and out["titles"] == ["Why Europa broke the rule"]
    clip = database.select("clips")[0]
    assert clip["approval_status"] == "pending" and clip["job_id"] == job["id"]
    assert (clip["start_seconds"], clip["end_seconds"]) == (1.0, 12.0)
    assert clip["transcript_excerpt"].startswith("We used to think") and "ocean under the ice" not in clip["transcript_excerpt"]
    assert clip["hook"] == "THE GOLDILOCKS ZONE WAS TOO SMALL"
    assert clip["route"] == ["youtube", "instagram"] and clip["score"] == 73.1 and clip["rank"] == 1
    assert "approval_status" not in clip["judge"] and clip["edit"]["story"]["frame"] == "myth_bust"
    assert db.get_row(database, "sources", source["id"])["status"] == "clipped"
    finished = db.get_row(database, "jobs", job["id"])
    assert finished["status"] == "done" and finished["result"]["first_set"] == 12 and finished["result"]["judged"] == 2
    # clipping the same source again adds no duplicate rows
    db.queue_job(database, "clip", source["id"])
    again = agent.cmd_claim(database)
    assert agent.cmd_clip(database, again["job"]["id"], replay=str(run_dir))["new_clip_rows"] == 0
    assert len(database.select("clips")) == 1


def test_clip_needs_a_claimed_job(setup):
    database, _, job, run_dir = setup
    out = agent.cmd_clip(database, job["id"], replay=str(run_dir))
    assert not out["ok"] and "claim it first" in out["error"]


def test_a_down_local_model_stops_the_run_and_can_retry(setup, monkeypatch):
    database, _, job, _ = setup

    def down(*args, **kwargs):
        raise pipeline.PipelineError("the local model is not reachable at http://localhost:11434/api/chat: start Ollama")

    monkeypatch.setattr(pipeline, "clip_from_link", down)
    agent.cmd_claim(database)
    out = agent.cmd_clip(database, job["id"])
    assert out["kind"] == "local_model_down" and out["retryable"] and out["stop_run"] and out["attempts"] == 1
    assert db.get_row(database, "jobs", job["id"])["error"].startswith("local_model_down")
    assert agent.cmd_requeue(database, job["id"])["requeued"]
    assert db.get_row(database, "jobs", job["id"])["status"] == "queued"


def test_a_source_with_nothing_to_clip_is_skipped(setup, monkeypatch):
    database, source, job, _ = setup
    monkeypatch.setattr(
        pipeline,
        "clip_from_link",
        lambda *a, **k: (_ for _ in ()).throw(pipeline.PipelineError("the local model found no candidate moments")),
    )
    agent.cmd_claim(database)
    out = agent.cmd_clip(database, job["id"])
    assert out["kind"] == "no_material" and not out["retryable"]
    assert db.get_row(database, "sources", source["id"])["status"] == "skipped"


@pytest.mark.parametrize(
    ("exc", "kind", "retry", "stop"),
    [
        (PermissionError("rights"), "rights", False, False),
        (db.DatabaseError("down"), "database", True, True),
        (subprocess.TimeoutExpired("claude", 900), "timeout", True, False),
        (pipeline.PipelineError("claude failed: Claude usage limit reached"), "claude_limit", True, True),
        (pipeline.PipelineError("claude failed: overloaded"), "claude_error", True, False),
        (pipeline.PipelineError("Claude's answer still fails the check:\n..."), "bad_answer", True, False),
        (pipeline.PipelineError("the captions are empty"), "no_material", False, False),
        (render.RenderError("ffmpeg failed"), "render", True, False),
        (ValueError("odd"), "unexpected", True, False),
    ],
)
def test_errors_are_classified(exc, kind, retry, stop):
    verdict = agent.classify_error(exc)
    assert (verdict["kind"], verdict["retryable"], verdict["stop_run"]) == (kind, retry, stop)


def test_source_checks():
    good = {"rights_status": "approved", "rights_proof": "CC BY", "media_url": "m", "captions_url": "c"}
    assert agent.source_problem(good) is None
    assert "rights_status" in agent.source_problem({**good, "rights_status": "pending"})
    assert "proof" in agent.source_problem({**good, "rights_proof": " "})
    assert "captions" in agent.source_problem({**good, "captions_url": None})
    assert agent.source_problem(None)
    assert agent.niche_for({"niche": "science_space"}) == "science_space" and agent.niche_for({"niche": "made_up"}) is None


def test_check_reports_problems_in_plain_words(setup, monkeypatch):
    database = setup[0]
    monkeypatch.setattr(agent, "_ollama_problem", lambda: "Ollama is not running (start the Ollama app)")
    out = agent.cmd_check(database)
    assert not out["ready"] and out["problems"] == ["Ollama is not running (start the Ollama app)"] and out["queued_jobs"] == 1
