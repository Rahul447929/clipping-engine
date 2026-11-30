"""Tools for the clipper agent (.claude/agents/clipper.md).

    uv run python -m clipper.agent check             # ready to run? (also requeues jobs left by a crashed run)
    uv run python -m clipper.agent start             # opens a row in agent_runs and prints its id
    uv run python -m clipper.agent claim             # claims the next clip job
    uv run python -m clipper.agent clip JOB_ID       # clips the job's source; records the clips as pending
    uv run python -m clipper.agent requeue JOB_ID    # retries a failed job that has attempts left
    uv run python -m clipper.agent finish RUN_ID --status done --summary "..." --counts '{"clips": 5}'

Every command prints one JSON object. The agent decides what to do next; these
commands do the work.

Guardrails, enforced here and again by the database:
- only sources with rights_status = 'approved' and recorded proof are clipped;
- every clip row starts as approval_status = 'pending';
- nothing is posted, and no database row is ever deleted.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from agents import config, db
from agents.env import REPO
from clipper import pipeline, reframe, render, streams, transcript
from clipper import prompt_library as pl

AGENT = "eyes"  # Eyes, the clipping agent (.claude/agents/eyes.md)
MIN_FREE_GB = 2


def limits() -> dict[str, Any]:
    return config.load()["clipper"]


def emit(obj: dict[str, Any]) -> None:
    print(json.dumps(obj, ensure_ascii=False, default=str))


# ---------------------------------------------------------------------------
# Sources
# ---------------------------------------------------------------------------


def source_problem(source: dict[str, Any] | None) -> str | None:
    """Why this source must not be clipped, or None when it may be."""
    if source is None:
        return "the job's source row does not exist"
    if source.get("rights_status") != "approved":
        return f"rights_status is '{source.get('rights_status')}': only approved sources are clipped"
    if not str(source.get("rights_proof") or "").strip():
        return "no rights proof is recorded for this source"
    if streams.needs_resolving(source):
        return None  # a YouTube page: its stream and captions links are resolved right before clipping
    if not source.get("media_url"):
        return "the source has no direct video link (media_url)"
    if not source.get("captions_url"):
        return "the source has no captions link (captions_url)"
    return None


def pipeline_source(source: dict[str, Any]) -> dict[str, Any]:
    return {
        "title": source.get("title") or "",
        "creator": source.get("creator") or "",
        "url": source.get("url") or source.get("media_url"),
        "description": source.get("description") or "",
        "license_type": source.get("license_type"),
        "rights_status": source.get("rights_status"),
        "rights_proof": source.get("rights_proof"),
    }


def niche_for(source: dict[str, Any]) -> str | None:
    niche = source.get("niche")
    return niche if niche and niche in pl.load_library().niches else None


def out_dir_for(source: dict[str, Any]) -> Path:
    return render.OUT_ROOT / f"{render.slug(source.get('title') or 'source')}-{str(source['id'])[:8]}"


# ---------------------------------------------------------------------------
# Errors: what failed, and what the agent should do about it
# ---------------------------------------------------------------------------


def classify_error(exc: BaseException) -> dict[str, Any]:
    """kind, whether a retry can help, whether the whole run should stop, whether the source is unusable."""
    text = str(exc).lower()

    def verdict(kind: str, retryable: bool, stop_run: bool = False, skip_source: bool = False) -> dict[str, Any]:
        return {"kind": kind, "retryable": retryable, "stop_run": stop_run, "skip_source": skip_source}

    if isinstance(exc, PermissionError):
        return verdict("rights", False)
    if isinstance(exc, streams.LinkError):
        if "no english captions" in text or "not a finished upload" in text or "clips need at least" in text:
            return verdict("no_material", False, skip_source=True)
        if "not a bot" in text or "too many requests" in text or "429" in text:
            return verdict("youtube_blocked", True, stop_run=True)
        if any(w in text for w in ("unavailable", "private video", "removed", "terminated")):
            return verdict("source_gone", False, skip_source=True)
        return verdict("links", True)
    if isinstance(exc, db.DatabaseError):
        return verdict("database", True, stop_run=True)
    if isinstance(exc, subprocess.TimeoutExpired):
        return verdict("timeout", True)
    if isinstance(exc, pipeline.PipelineError):
        if "not reachable" in text:
            return verdict("local_model_down", True, stop_run=True)
        if "claude failed" in text and any(w in text for w in ("limit", "usage", "quota", "rate")):
            return verdict("claude_limit", True, stop_run=True)
        if "claude failed" in text:
            return verdict("claude_error", True)
        if "captions are empty" in text or "found no candidate" in text or "do not match" in text or "no speech" in text:
            return verdict("no_material", False, skip_source=True)
        if "still fails the check" in text:
            return verdict("bad_answer", True)
        if "context window" in text:
            return verdict("prompt_too_long", False)
        return verdict("pipeline", True)
    if isinstance(exc, render.RenderError):
        if "do not match" in text:
            return verdict("no_material", False, skip_source=True)
        return verdict("render", True)
    if isinstance(exc, (urllib.error.URLError, ConnectionError, TimeoutError)):
        return verdict("network", True)
    return verdict("unexpected", True)


# ---------------------------------------------------------------------------
# Recording clips
# ---------------------------------------------------------------------------


def _read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def clip_rows(job: dict[str, Any], source: dict[str, Any], summary: dict[str, Any], out_dir: Path) -> list[dict[str, Any]]:
    """One clips row per rendered clip in a finished run folder."""
    lines = None  # runs saved before excerpts were kept: read the stored captions link again
    if any("excerpt" not in item for item in summary.get("clips", [])) and summary.get("lines_source"):
        lib = pl.load_library()
        lines = pl.lines_from_segments(lib, transcript.parse_captions(transcript.read_text(summary["lines_source"])))
    claude = pipeline.models()["claude"]
    rows = []
    for item in summary.get("clips", []):
        folder = out_dir / item["folder"]
        edit = _read_json(folder / "edit.json")
        card = {k: v for k, v in _read_json(folder / "judge.json").items() if k not in ("approval_status", "assigned_channel")}
        post = _read_json(folder / "post.json")
        clip = edit["clip"]
        segments = edit["timeline"]["segments"]
        rows.append(
            {
                "source_id": source["id"],
                "job_id": job["id"],
                "start_seconds": round(min(s["src_start"] for s in segments), 3),
                "end_seconds": round(max(s["src_end"] for s in segments), 3),
                "transcript_excerpt": item["excerpt"] if "excerpt" in item else pipeline.clip_excerpt(lines, clip),
                "hook": (clip.get("hook_card") or "").replace(" | ", " ") or None,
                "title": (post.get("youtube") or {}).get("title") or clip.get("title"),
                "caption": (post.get("instagram") or {}).get("caption") or clip.get("caption"),
                "model_used": (
                    f"{pipeline.LLAMA_MODEL} first set; {claude['judge']['model']} judge (effort {claude['judge']['effort']}), "
                    f"{claude['final_pick']['model']} edit (effort {claude['final_pick']['effort']})"
                ),
                "score": card.get("best_total"),
                "file_path": str((folder / "clip.mp4").relative_to(REPO)) if folder.is_relative_to(REPO) else str(folder / "clip.mp4"),
                "approval_status": "pending",
                "niche": edit.get("niche") or source.get("niche"),
                "rank": card.get("rank") or item.get("rank"),
                "route": card.get("route") or item.get("route") or [],
                "totals": card.get("totals") or item.get("totals") or {},
                "judge": card,
                "edit": {
                    **{k: edit.get(k) for k in ("format", "genre", "layout", "face_tracking", "caption_style", "story", "motion", "why")},
                    **{k: clip.get(k) for k in ("moment_type", "hook_card", "annotations", "ending")},
                    "timeline": edit.get("timeline"),
                    "output": edit.get("output"),
                    "notes": edit.get("notes"),
                    "problems": edit.get("problems"),
                },
                "post": post,
            }
        )
    return rows


def record(database: db.Database, job: dict[str, Any], source: dict[str, Any], summary: dict[str, Any], out_dir: Path) -> dict[str, Any]:
    """Write the pending clips, mark the source clipped and the job done."""
    rows = clip_rows(job, source, summary, out_dir)
    inserted = database.insert("clips", rows, on_conflict="source_id,start_seconds,end_seconds") if rows else []
    note = None if rows else "the judge kept no clip above the bar"
    database.update("sources", {"id": source["id"]}, {"status": "clipped", "notes": note})
    judge_info = summary.get("judge") or {}
    result = {
        "clips": len(rows),
        "new_clip_rows": len(inserted),
        "folder": str(out_dir.relative_to(REPO)) if out_dir.is_relative_to(REPO) else str(out_dir),
        "first_set": len(summary.get("first_set") or []),
        "judged": len(judge_info.get("cards") or {}),
        "seconds": summary.get("seconds"),
    }
    db.finish_job(database, job["id"], "done", result=result)
    return {
        **result,
        "titles": [r["title"] for r in rows],
        "ranks": [{"rank": r["rank"], "totals": r["totals"], "route": r["route"]} for r in rows],
        "note": note,
    }


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------


def _ollama_problem() -> str | None:
    try:
        with urllib.request.urlopen(pipeline.OLLAMA_URL.replace("/api/chat", "/api/tags"), timeout=5) as response:
            models = [m.get("name") for m in json.loads(response.read()).get("models", [])]
    except (urllib.error.URLError, TimeoutError, OSError):
        return "Ollama is not running (start the Ollama app)"
    if pipeline.LLAMA_MODEL not in models:
        return f"the local model {pipeline.LLAMA_MODEL} is not installed in Ollama"
    return None


def cmd_check(database: db.Database) -> dict[str, Any]:
    problems, queued, requeued, retried = [], None, [], []
    try:
        requeued = db.requeue_stale(database, "clip", limits()["stale_after_minutes"])
        retried = requeue_retryable(database, limits()["max_attempts"])
        queued = len(database.select("jobs", {"type": "clip", "status": "queued"}, columns="id"))
    except db.DatabaseError as exc:
        problems.append(str(exc))
    if problem := _ollama_problem():
        problems.append(problem)
    if not shutil.which("claude"):
        problems.append("the claude command is not on PATH")
    try:
        reframe.ffmpeg_path()
    except FileNotFoundError as exc:
        problems.append(str(exc))
    free_gb = shutil.disk_usage(REPO).free / 1e9
    if free_gb < MIN_FREE_GB:
        problems.append(f"only {free_gb:.1f} GB free on disk")
    return {
        "ready": not problems,
        "problems": problems,
        "queued_jobs": queued,
        "requeued_stale": requeued,
        "retrying": retried,
        "max_jobs_per_run": limits()["max_jobs_per_run"],
    }


def cmd_claim(database: db.Database) -> dict[str, Any]:
    job = db.claim_job(database, "clip")
    if job is None:
        return {"job": None, "message": "the queue is empty"}
    source = db.get_row(database, "sources", job["ref_id"]) if job.get("ref_id") else None
    if problem := source_problem(source):
        db.finish_job(database, job["id"], "failed", error=f"source: {problem}")
        return {"job": job["id"], "skipped": problem}
    return {
        "job": {"id": job["id"], "attempts": job["attempts"], "max_attempts": limits()["max_attempts"]},
        "source": {k: source.get(k) for k in ("id", "title", "creator", "niche", "duration_seconds", "license_type")},
    }


def cmd_clip(database: db.Database, job_id: str, replay: str | None = None) -> dict[str, Any]:
    job = db.get_row(database, "jobs", job_id)
    if job is None or job["type"] != "clip":
        return {"ok": False, "kind": "usage", "retryable": False, "stop_run": False, "error": f"no clip job {job_id}"}
    if job["status"] != "running":
        return {"ok": False, "kind": "usage", "retryable": False, "stop_run": False, "error": f"job is '{job['status']}': claim it first"}
    source = db.get_row(database, "sources", job["ref_id"]) if job.get("ref_id") else None
    if problem := source_problem(source):
        db.finish_job(database, job_id, "failed", error=f"source: {problem}")
        return {"ok": False, "job": job_id, "kind": "source", "retryable": False, "stop_run": False, "error": problem}
    out_dir = Path(replay) if replay else out_dir_for(source)
    saved = _read_json(out_dir / "run.json")
    try:
        if replay and not saved:
            raise FileNotFoundError(f"no run.json in {out_dir}")
        if saved and saved.get("stage", "done") == "done":
            summary, how = saved, "recorded a finished run"
        elif saved.get("stage") == "edited":
            summary, how = pipeline.resume(out_dir), "rendered a saved edit again (no model calls)"
        else:
            links = streams.resolve(source, min_height=limits().get("min_source_height", streams.MIN_HEIGHT))
            summary = pipeline.clip_from_link(
                links.video, pipeline_source(source), links.captions, out_dir, niche_for(source),
                audio_url=links.audio, links_via=links.via,
            )  # fmt: skip
            how = "clipped from the link"
        done = record(database, job, source, summary, out_dir)
    except Exception as exc:  # noqa: BLE001 - the agent gets a verdict for every failure, never a traceback
        info = classify_error(exc)
        message = str(exc)[:1500]
        db.finish_job(database, job_id, "failed", error=f"{info['kind']}: {message}", result={k: info[k] for k in ("kind", "retryable")})
        if info["skip_source"]:
            database.update("sources", {"id": source["id"]}, {"status": "skipped", "notes": message[:500]})
        return {
            "ok": False,
            "job": job_id,
            "attempts": job["attempts"],
            "max_attempts": limits()["max_attempts"],
            **info,
            "error": message[:600],
        }
    return {"ok": True, "job": job_id, "how": how, **done}


def requeue_retryable(database: db.Database, max_attempts: int) -> list[str]:
    """At the start of a run, failed clip jobs that a retry can help go back in the queue (never twice in one run)."""
    requeued = []
    for job in database.select("jobs", {"type": "clip", "status": "failed"}, order="updated_at", limit=50):
        if (job.get("result") or {}).get("retryable") and db.requeue_job(database, job, max_attempts):
            requeued.append(job["id"])
    return requeued


def cmd_requeue(database: db.Database, job_id: str) -> dict[str, Any]:
    job = db.get_row(database, "jobs", job_id)
    if job is None:
        return {"requeued": False, "error": f"no job {job_id}"}
    ok = db.requeue_job(database, job, limits()["max_attempts"])
    return {"requeued": ok, "attempts": job["attempts"], "max_attempts": limits()["max_attempts"]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m clipper.agent", description="Tools for the clipper agent.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="is everything ready? (requeues jobs left by a crashed run)")
    sub.add_parser("start", help="open a run in agent_runs")
    sub.add_parser("claim", help="claim the next clip job")
    clip = sub.add_parser("clip", help="clip the claimed job's source and record its clips as pending")
    clip.add_argument("job_id")
    clip.add_argument("--replay", help="record an already finished run folder instead of clipping again (no model calls)")
    requeue = sub.add_parser("requeue", help="put a failed job back in the queue if it has attempts left")
    requeue.add_argument("job_id")
    finish = sub.add_parser("finish", help="close the run with a summary")
    finish.add_argument("run_id")
    finish.add_argument("--status", choices=["done", "stopped", "failed"], required=True)
    finish.add_argument("--summary", required=True)
    finish.add_argument("--counts", default="{}", help='JSON object, e.g. \'{"jobs": 2, "clips": 9}\'')
    args = parser.parse_args(argv)

    try:
        database = db.connect()
        if args.command == "check":
            out = cmd_check(database)
        elif args.command == "start":
            out = {"run": db.start_run(database, AGENT)}
        elif args.command == "claim":
            out = cmd_claim(database)
        elif args.command == "clip":
            out = cmd_clip(database, args.job_id, args.replay)
        elif args.command == "requeue":
            out = cmd_requeue(database, args.job_id)
        else:
            db.finish_run(database, args.run_id, args.status, args.summary, json.loads(args.counts))
            out = {"ok": True}
    except db.DatabaseError as exc:
        emit({"ok": False, "kind": "database", "retryable": True, "stop_run": True, "error": str(exc)[:600]})
        return 1
    emit(out)
    return 0 if out.get("ok", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
