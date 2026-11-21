"""Clip a video from its link, end to end, without storing the source.

    uv run python -m clipper.pipeline --url VIDEO_LINK --captions CAPTIONS_LINK \\
        --title "..." --creator "..." --licence public-domain --rights approved \\
        --rights-proof "..." --niche science_space

Steps: probe the link, read the captions into memory, classify the format
(rules, then the local model if unclear) and the genre (local model), let the
local model propose a first set of 10 or more candidate clips, screen them with
Claude if there are very many, let Claude judge every candidate against the
platform rubric and keep the best (up to 5), let Claude write the edit and the
story layer for the winners, check (and repair once), then render each clip by
reading only the needed seconds from the link.

Only the finished clip packages are written. The source video is never saved.
Every clip is ``pending``: nothing is posted.

Model calls go straight to Ollama (local) and Claude Code headless (``claude -p``).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from clipper import judge as jd
from clipper import prompt_library as pl
from clipper import reframe, render, transcript

OLLAMA_URL = "http://localhost:11434/api/chat"
LLAMA_MODEL = "llama3.2:3b"
CAPTIONS_SLACK_S = 30  # captions may end a little after the picture; more than this means they belong to another cut
MIN_CAPTION_WORDS_PER_MIN = 40  # people talking run at 120-180; placeholder captions ("[ambient]") at almost 0


class PipelineError(RuntimeError):
    pass


def ask_llama(lib: pl.Library, prompt: pl.Prompt, log: list[dict[str, Any]], max_tokens: int | None = None) -> Any:
    """One structured call to the local model. Returns parsed JSON."""
    cfg = lib.taxonomy["shortlist"]["llama"]
    body = {
        "model": LLAMA_MODEL,
        "stream": False,
        "format": prompt.schema,
        "messages": [{"role": "system", "content": prompt.system}, {"role": "user", "content": prompt.user}],
        "options": {"temperature": cfg["temperature"], "num_ctx": cfg["num_ctx"], "num_predict": max_tokens or cfg["max_output_tokens"]},
    }
    request = urllib.request.Request(OLLAMA_URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    started = time.time()
    try:
        with urllib.request.urlopen(request, timeout=600) as response:
            out = json.loads(response.read())
    except urllib.error.URLError as exc:
        raise PipelineError(f"the local model is not reachable at {OLLAMA_URL}: start Ollama ({exc.reason})") from exc
    if out.get("prompt_eval_count", 0) + out.get("eval_count", 0) >= cfg["num_ctx"]:
        raise PipelineError(f"{prompt.stage}: the prompt filled the model's context window; it may have been cut")
    log.append(
        {
            "stage": prompt.stage,
            "model": LLAMA_MODEL,
            "seconds": round(time.time() - started, 1),
            "prompt_tokens": out.get("prompt_eval_count"),
        }
    )
    return pl.parse_json(out["message"]["content"])


def ask_claude(prompt: pl.Prompt, user: str | None, log: list[dict[str, Any]], effort: str | None = None, timeout: int = 900) -> str:
    """One call to Claude Code headless, no tools. Returns the answer text."""
    cmd = ["claude", "-p", "--system-prompt", prompt.system, "--tools", "", "--no-session-persistence", "--output-format", "json"]
    if effort:
        cmd += ["--effort", effort]
    started = time.time()
    run = subprocess.run(cmd, input=user or prompt.user, capture_output=True, text=True, timeout=timeout, check=False)
    if run.returncode != 0:
        raise PipelineError(f"claude failed: {run.stderr.strip()[:400]}")
    envelope = json.loads(run.stdout)
    usage = envelope.get("usage", {})
    log.append(
        {
            "stage": prompt.stage,
            "model": "claude",
            "effort": effort or "default",
            "seconds": round(time.time() - started, 1),
            "output_tokens": usage.get("output_tokens"),
        }
    )
    return envelope.get("result", "")


def judge_candidates(
    lib: pl.Library,
    source: dict[str, Any],
    lines: list[dict[str, Any]],
    candidates: list[dict[str, Any]],
    c: dict[str, Any],
    niche_id: str | None,
    log: list,
) -> tuple[dict[str, Any], Any, bool]:
    """Claude judges every candidate and keeps the best. Returns (result, answer, repaired)."""
    judge = jd.load_judge()
    keep = min(judge.rubric["keep"], pl.max_clips_for(lib, source))
    prompt = jd.build_judge(lib, judge, c["format"], c["genre"], source, lines, candidates, niche_id=niche_id, keep=keep)
    run = judge.rubric["run"]

    def attempt(user: str | None) -> tuple[str, Any, dict[str, Any]]:
        text = ask_claude(prompt, user, log, effort=run["effort"], timeout=run["timeout_s"])
        try:
            answer = pl.parse_json(text)
        except ValueError as exc:
            return text, None, {"errors": [f"the answer is not valid JSON: {exc}"], "warnings": [], "cards": {}, "winners": []}
        return text, answer, jd.check_judge(lib, judge, answer, lines, candidates, keep)

    text, answer, result = attempt(None)
    repaired = False
    if result["errors"]:
        text, answer, result = attempt(prompt.user + "\n\n" + pl.build_repair(lib, result["errors"], text))
        repaired = True
    if result["errors"]:
        raise PipelineError("the judge's answer still fails the check:\n" + "\n".join(result["errors"]))
    return result, answer, repaired


def classify(
    lib: pl.Library, source: dict[str, Any], lines: list[dict[str, Any]], probe: dict[str, Any], niche_id: str | None, log: list
) -> dict[str, Any]:
    sample = " ".join(line["text"] for line in lines[:12])
    rules = pl.classify_format_by_rules(lib, source, probe, sample, niche_id)
    if rules["decided"]:
        format_answer = {"format": rules["format"], "confidence": "high", "reason": rules["reason"]}
    else:
        format_answer = ask_llama(lib, pl.build_classify_format(lib, source, probe, sample, among=rules["ask_among"]), log, 200)
    cfg = lib.taxonomy["classification"]["genre_samples"]
    samples = pl.sample_transcript(lines, cfg["count"], cfg["words_each"], cfg["positions"])
    format_id = format_answer["format"] if format_answer["format"] in lib.formats else lib.taxonomy["fallbacks"]["format"]
    genre_answer = ask_llama(lib, pl.build_classify_genre(lib, source, samples, format_id, niche_id), log, 200)
    settled = pl.settle_classification(lib, format_answer, genre_answer)
    settled["format_reason"] = format_answer.get("reason", "")
    settled["genre_reason"] = genre_answer.get("reason", "")
    return settled


def shortlist(lib: pl.Library, source: dict[str, Any], lines: list[dict[str, Any]], c: dict[str, Any], niche_id: str | None, log: list):
    windows = pl.make_windows(lib, lines)
    moments: list[dict[str, Any]] = []
    notes: list[str] = []
    for i, window in enumerate(windows, 1):
        prompt = pl.build_shortlist(
            lib, c["genre"], window, title=source.get("title", ""), window_index=i, window_count=len(windows),
            second_genre_id=c.get("second_genre"), niche_id=niche_id,
        )  # fmt: skip
        kept, window_notes = pl.check_shortlist(lib, ask_llama(lib, prompt, log), window)
        moments += kept
        notes += window_notes
    moments += pl.marker_moments(lib, lines, c["genre"])
    return pl.merge_candidates(lib, moments, lines, c["genre"]) if moments else [], notes


def clip_from_link(
    url: str,
    source: dict[str, Any],
    captions: str,
    out_dir: Path,
    niche_id: str | None = None,
    force_layout: str | None = None,
) -> dict[str, Any]:
    """Run the whole pipeline on one link. Returns the run summary (also written to run.json)."""
    lib = pl.load_library()
    if source.get("rights_status") != "approved" or not str(source.get("rights_proof") or "").strip():
        raise PermissionError("only sources with rights_status = approved and recorded rights proof may be clipped")
    if niche_id:
        pl._need(lib.niches, niche_id, "niche")
    started = time.time()
    log: list[dict[str, Any]] = []
    out_dir.mkdir(parents=True, exist_ok=True)

    info = reframe.probe_video(url)
    source = {**source, "url": source.get("url") or url, "duration_seconds": info["duration"]}
    lines = pl.lines_from_segments(lib, transcript.parse_captions(transcript.read_text(captions)))
    if not lines:
        raise PipelineError("the captions are empty")
    if problem := captions_problem(lines, info["duration"]):
        raise PipelineError(problem)
    probe = reframe.visual_probe(url, info)
    c = classify(lib, source, lines, probe, niche_id, log)
    first_set, shortlist_notes = shortlist(lib, source, lines, c, niche_id, log)
    if not first_set:
        raise PipelineError("the local model found no candidate moments")
    reserve = sum(1 for cand in first_set if cand.get("reserve"))
    shortlist_notes.insert(0, f"first set: {len(first_set)} candidate clips ({reserve} from the reserve)")
    candidates, screen_notes = first_set, []
    if pl.needs_screening(lib, candidates):
        screen = pl.build_screen(lib, c["genre"], source, lines, candidates)
        candidates, screen_notes = pl.apply_screen(lib, pl.parse_json(ask_claude(screen, None, log)), candidates)

    judged, judge_answer, judge_repaired = judge_candidates(lib, source, lines, candidates, c, niche_id, log)
    winners = jd.for_final_pick(judged["winners"])
    judge_summary = {
        "kept": [w["id"] for w in winners],
        "cards": judged["cards"],
        "comparison": (judge_answer or {}).get("comparison", ""),
        "warnings": judged["warnings"],
        "repaired": judge_repaired,
    }
    vertical = pl.is_vertical(lib, probe)
    if not winners:
        summary = {
            "stage": "done",
            "finished_at": datetime.now(UTC).isoformat(timespec="seconds"),
            "seconds": round(time.time() - started, 1),
            "video_link": url,
            "source_saved": False,
            "classification": c,
            "first_set": [
                {k: v for k, v in cand.items() if k in ("id", "start_line", "end_line", "votes", "type", "about", "reserve")}
                for cand in first_set
            ],
            "judge": judge_summary,
            "clips": [],
            "model_calls": log,
        }
        (out_dir / "run.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
        return summary
    candidates = winners
    max_clips = len(winners)
    prompt = pl.build_final_pick(
        lib, c["format"], c["genre"], source, lines, candidates, classification=c, niche_id=niche_id, vertical=vertical, max_clips=max_clips
    )
    answer_text = ask_claude(prompt, None, log)
    check_args = {"second_genre_id": prompt.meta["second_genre"], "niche_id": niche_id, "vertical": vertical, "max_clips": max_clips}
    try:
        answer = pl.parse_json(answer_text)
        result = pl.check_final_pick(lib, answer, lines, candidates, c["format"], c["genre"], **check_args)
    except ValueError as exc:
        answer, result = None, {"errors": [f"the answer is not valid JSON: {exc}"], "clips": [], "warnings": []}
    repaired = False
    if result["errors"]:
        answer_text = ask_claude(prompt, prompt.user + "\n\n" + pl.build_repair(lib, result["errors"], answer_text), log)
        answer = pl.parse_json(answer_text)
        result = pl.check_final_pick(lib, answer, lines, candidates, c["format"], c["genre"], **check_args)
        repaired = True
    if result["errors"]:
        raise PipelineError("Claude's answer still fails the check:\n" + "\n".join(result["errors"]))

    summary = {
        "stage": "edited",
        "seconds": round(time.time() - started, 1),
        "source": {
            k: source.get(k) for k in ("title", "creator", "url", "license_type", "rights_status", "rights_proof", "duration_seconds")
        },
        "video_link": url,
        "source_saved": False,
        "niche": niche_id,
        "probe": probe,
        "classification": c,
        "candidates_full": candidates,
        "lines_source": captions,
        "first_set": [
            {k: v for k, v in cand.items() if k in ("id", "start_line", "end_line", "votes", "type", "about", "reserve")}
            for cand in first_set
        ],
        "candidates": [
            {k: v for k, v in cand.items() if k in ("id", "start_line", "end_line", "votes", "type", "about")} for cand in candidates
        ],
        "judge": judge_summary,
        "shortlist_notes": shortlist_notes,
        "screen_notes": screen_notes,
        "answer": answer,
        "repaired": repaired,
        "check_warnings": result["warnings"],
        "winner_cards": {w["id"]: w["judge"] for w in winners},
        "force_layout": force_layout,
        "clips": [],
        "model_calls": log,
    }
    # Saved before rendering: if a render fails, a retry renders again from here without any model calls.
    (out_dir / "run.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return render_all(lib, summary, result["clips"], lines, info, out_dir, started)


def captions_problem(cues: list[dict[str, Any]], video_seconds: float | None) -> str | None:
    """Why these captions can't drive clipping: empty, from another cut of the video, or almost no speech."""
    if not cues:
        return "the captions are empty"
    end = max(float(c["end"]) for c in cues)
    if mismatch := captions_mismatch(end, video_seconds):
        return mismatch
    words = sum(1 for c in cues for w in str(c["text"]).split() if not (w.startswith("[") or w.endswith("]")))
    minutes = (video_seconds or end) / 60
    if minutes >= 1 and words / minutes < MIN_CAPTION_WORDS_PER_MIN:
        return f"the captions hold almost no speech: {words} words for {minutes:.0f} min of video"
    return None


def captions_mismatch(captions_end: float, video_seconds: float | None) -> str | None:
    """Captions that run well past the end of the video belong to another cut of it: timings would point at the wrong moments."""
    if video_seconds and captions_end > video_seconds + CAPTIONS_SLACK_S:
        return (
            f"the captions do not match the video: they run to {captions_end / 60:.1f} min, "
            f"but the video is {video_seconds / 60:.1f} min long"
        )
    return None


def render_all(
    lib: pl.Library,
    summary: dict[str, Any],
    clips: list[dict[str, Any]],
    lines: list[dict[str, Any]],
    info: dict[str, Any],
    out_dir: Path,
    started: float,
) -> dict[str, Any]:
    """Render every checked clip of an edited run and write the finished run.json."""
    c, niche_id, url = summary["classification"], summary.get("niche"), summary["video_link"]
    source = {**summary["source"]}
    reports = []
    for index, clip in enumerate(clips, 1):
        clip_dir = out_dir / f"clip_{index:02d}"
        reports.append(
            render.render_clip(
                lib, url, source, clip, lines, c["format"], c["genre"], clip_dir, niche_id, summary.get("force_layout"), info
            )
        )
        card = summary.get("winner_cards", {}).get(clip["candidate_id"], {})
        verdict = {"niche": niche_id, "approval_status": "pending", "assigned_channel": None, **card}
        (clip_dir / "judge.json").write_text(json.dumps(verdict, indent=2, ensure_ascii=False), encoding="utf-8")
        reports[-1]["judge"] = card
    summary = {
        **summary,
        "stage": "done",
        "finished_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "seconds": round(time.time() - started, 1),
        "clips": [
            {
                "folder": f"clip_{i:02d}",
                "rank": (r.get("judge") or {}).get("rank"),
                "route": (r.get("judge") or {}).get("route"),
                "totals": (r.get("judge") or {}).get("totals"),
                **{k: r[k] for k in ("output", "layout", "face_tracking", "notes", "problems")},
            }
            for i, r in enumerate(reports, 1)
        ],
    }
    (out_dir / "run.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary


def resume(run_dir: Path) -> dict[str, Any]:
    """Finish a run whose edit was saved but whose render failed, with no model calls."""
    lib = pl.load_library()
    started = time.time()
    summary = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    if summary.get("stage") != "edited":
        raise PipelineError(f"{run_dir} is not waiting for a render (stage {summary.get('stage')})")
    lines = pl.lines_from_segments(lib, transcript.parse_captions(transcript.read_text(summary["lines_source"])))
    c = summary["classification"]
    result = pl.check_final_pick(
        lib, summary["answer"], lines, summary["candidates_full"], c["format"], c["genre"],
        second_genre_id=c.get("second_genre"), niche_id=summary.get("niche"), vertical=pl.is_vertical(lib, summary.get("probe")),
        max_clips=len(summary.get("winner_cards") or {}) or None,
    )  # fmt: skip
    if result["errors"]:
        raise PipelineError("the saved edit no longer passes the check:\n" + "\n".join(result["errors"]))
    info = reframe.probe_video(summary["video_link"])
    return render_all(lib, summary, result["clips"], lines, info, run_dir, started)


def rerender(run_dir: Path, force_layout: str | None = None) -> list[dict[str, Any]]:
    """Render a finished run again from its saved answer, with no model calls."""
    lib = pl.load_library()
    run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
    source = {**run["source"]}
    lines = pl.lines_from_segments(lib, transcript.parse_captions(transcript.read_text(run["lines_source"])))
    c = run["classification"]
    candidates = run.get("candidates_full")
    if not candidates:  # runs saved before full candidates were kept: rebuild their context
        moments = [{"score": 8, "rank": 1, "quote": "", "about": "", **cand} for cand in run["candidates"]]
        candidates = pl.merge_candidates(lib, moments, lines, c["genre"])
    probe_vertical = pl.is_vertical(lib, run.get("probe"))
    result = pl.check_final_pick(
        lib, run["answer"], lines, candidates, c["format"], c["genre"],
        second_genre_id=c.get("second_genre"), niche_id=run.get("niche"), vertical=probe_vertical,
    )  # fmt: skip
    if result["errors"]:
        raise PipelineError("the saved answer no longer passes the check:\n" + "\n".join(result["errors"]))
    info = reframe.probe_video(run["video_link"])
    return [
        render.render_clip(
            lib,
            run["video_link"],
            source,
            clip,
            lines,
            c["format"],
            c["genre"],
            run_dir / f"clip_{i:02d}",
            run.get("niche"),
            force_layout,
            info,
        )
        for i, clip in enumerate(result["clips"], 1)
    ]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m clipper.pipeline", description="Clip a video from its link, without storing it.")
    parser.add_argument("--url", required=True, help="direct link to the video file")
    parser.add_argument("--captions", required=True, help="link (or path) to SRT or WebVTT captions for the video")
    parser.add_argument("--title", required=True)
    parser.add_argument("--creator", required=True)
    parser.add_argument("--page-url", help="the public page for the video, used in the credit line")
    parser.add_argument("--description", default="")
    parser.add_argument(
        "--licence", "--license", dest="licence", required=True, choices=list(pl.load_library().taxonomy["credit_templates"])
    )
    parser.add_argument("--rights", required=True, choices=["approved", "pending", "rejected"])
    parser.add_argument("--rights-proof", required=True, help="where the right to clip comes from (licence page, campaign, permission)")
    parser.add_argument("--niche", help="niche id")
    parser.add_argument("--layout", choices=render.IMPLEMENTED_LAYOUTS, help="force a layout")
    parser.add_argument("--out", help="where to write the finished packages (default: data/clips/<title>)")
    args = parser.parse_args(argv)
    source = {
        "title": args.title,
        "creator": args.creator,
        "url": args.page_url or args.url,
        "description": args.description,
        "license_type": args.licence,
        "rights_status": args.rights,
        "rights_proof": args.rights_proof,
    }
    out_dir = Path(args.out) if args.out else render.OUT_ROOT / render.slug(args.title)
    try:
        summary = clip_from_link(args.url, source, args.captions, out_dir, args.niche, args.layout)
    except (PipelineError, PermissionError, render.RenderError) as exc:
        print(f"ERROR  {exc}", file=sys.stderr)
        return 1
    c = summary["classification"]
    print(f"classified: {c['format']} ({c['format_confidence']}), {c['genre']} ({c['genre_confidence']})")
    print(f"first set: {len(summary['first_set'])}, judged: {len(summary['judge']['cards'])}, kept: {len(summary['judge']['kept'])}, "
          f"clips: {len(summary['clips'])}, total {summary['seconds']} s")  # fmt: skip
    for clip in summary["clips"]:
        totals = clip.get("totals") or {}
        print(
            f"  {clip['folder']}: rank {clip.get('rank')}, YouTube {totals.get('youtube')}, Instagram {totals.get('instagram')}, "
            f"post to {' and '.join(clip.get('route') or [])}; {clip['output']['duration_s']:.1f} s, layout {clip['layout']['used']}, "
            f"problems: {clip['problems'] or 'none'}"
        )
        for note in clip["notes"]:
            print(f"     note: {note}")
    print(f"packages in {out_dir} (source video not saved)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
