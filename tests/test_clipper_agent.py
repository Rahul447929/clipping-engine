"""The clipper agent's tools: claiming, clipping, recording pending clips and handling failures."""

from __future__ import annotations

import json
import subprocess

import pytest

from agents import db
from clipper import agent, pipeline, render, streams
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
        (streams.LinkError("the video has no English captions"), "no_material", False, False),
        (streams.LinkError("yt-dlp could not read u: Sign in to confirm you're not a bot"), "youtube_blocked", True, True),
        (streams.LinkError("yt-dlp could not read u: Video unavailable"), "source_gone", False, False),
        (streams.LinkError("YouTube refused every stream of 720p or more for this video right now"), "links", True, False),
        (streams.LinkError("the video is only 360p; clips need at least 720p"), "no_material", False, False),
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
    youtube = {"rights_status": "approved", "rights_proof": "CC BY", "platform": "youtube", "url": "https://www.youtube.com/watch?v=a"}
    assert agent.source_problem(youtube) is None  # its links are resolved right before clipping
    assert "rights_status" in agent.source_problem({**youtube, "rights_status": "pending"})
    assert agent.niche_for({"niche": "science_space"}) == "science_space" and agent.niche_for({"niche": "made_up"}) is None


def test_check_reports_problems_in_plain_words(setup, monkeypatch):
    database = setup[0]
    monkeypatch.setattr(agent, "_ollama_problem", lambda: "Ollama is not running (start the Ollama app)")
    out = agent.cmd_check(database)
    assert not out["ready"] and out["problems"] == ["Ollama is not running (start the Ollama app)"] and out["queued_jobs"] == 1


def test_failed_jobs_are_retried_at_the_next_check_not_in_the_same_run(setup, monkeypatch):
    database, _, job, _ = setup
    monkeypatch.setattr(pipeline, "clip_from_link", lambda *a, **k: (_ for _ in ()).throw(render.RenderError("ffmpeg failed")))
    monkeypatch.setattr(agent, "_ollama_problem", lambda: None)
    agent.cmd_claim(database)
    assert agent.cmd_clip(database, job["id"])["kind"] == "render"
    assert agent.cmd_claim(database)["job"] is None  # not picked up again in this run
    assert agent.cmd_check(database)["retrying"] == [job["id"]]
    assert agent.cmd_claim(database)["job"]["attempts"] == 2


def test_a_permanent_failure_is_not_retried(setup, monkeypatch):
    database, source, job, _ = setup
    mismatch = pipeline.captions_mismatch(2162, 1165.6)
    assert "do not match" in mismatch
    assert pipeline.captions_mismatch(1180, 1165.6) is None  # a few seconds over is fine
    monkeypatch.setattr(pipeline, "clip_from_link", lambda *a, **k: (_ for _ in ()).throw(pipeline.PipelineError(mismatch)))
    agent.cmd_claim(database)
    out = agent.cmd_clip(database, job["id"])
    assert out["kind"] == "no_material" and not out["retryable"]
    assert db.get_row(database, "sources", source["id"])["status"] == "skipped"
    assert agent.requeue_retryable(database, 3) == []


def test_a_saved_edit_is_rendered_again_without_model_calls(setup, monkeypatch):
    database, source, job, run_dir = setup
    assert agent.out_dir_for(source).name.endswith(source["id"][:8])
    finished = json.loads((run_dir / "run.json").read_text())
    (run_dir / "run.json").write_text(json.dumps({**finished, "stage": "edited", "clips": []}))
    monkeypatch.setattr(agent, "out_dir_for", lambda s: run_dir)
    calls = []

    def fake_resume(folder):
        calls.append(folder)
        return finished

    monkeypatch.setattr(pipeline, "resume", fake_resume)
    monkeypatch.setattr(pipeline, "clip_from_link", lambda *a, **k: pytest.fail("the models were called again"))
    agent.cmd_claim(database)
    out = agent.cmd_clip(database, job["id"])
    assert calls == [run_dir] and out["how"].startswith("rendered a saved edit") and out["clips"] == 1


def test_a_youtube_source_is_clipped_from_freshly_resolved_links(setup, monkeypatch):
    database, source, job, _ = setup
    database.update("sources", {"id": source["id"]}, {"platform": "youtube", "url": "https://www.youtube.com/watch?v=abcDEF12345",
                                                      "media_url": None, "captions_url": None})  # fmt: skip
    resolved = streams.Links(video="https://v.example/video", audio="https://v.example/audio", captions=[("auto", "https://c.example/en")],
                             via="youtube")  # fmt: skip
    monkeypatch.setattr(streams, "resolve", lambda src, **kw: resolved)
    seen = {}

    def fake_clip(url, src, captions, out_dir, niche, **kw):
        seen.update(url=url, captions=captions, **kw)
        raise pipeline.PipelineError("the local model found no candidate moments")

    monkeypatch.setattr(pipeline, "clip_from_link", fake_clip)
    agent.cmd_claim(database)
    agent.cmd_clip(database, job["id"])
    assert seen == {"url": "https://v.example/video", "captions": [("auto", "https://c.example/en")],
                    "audio_url": "https://v.example/audio", "links_via": "youtube"}  # fmt: skip


def test_a_finished_run_keeps_excerpts_so_recording_needs_no_captions_link(setup):
    database, _, job, run_dir = setup
    summary = json.loads((run_dir / "run.json").read_text())
    summary["lines_source"] = None
    summary["clips"][0]["excerpt"] = "Words kept with the run."
    (run_dir / "run.json").write_text(json.dumps(summary))
    agent.cmd_claim(database)
    agent.cmd_clip(database, job["id"], replay=str(run_dir))
    assert database.select("clips")[0]["transcript_excerpt"] == "Words kept with the run."
