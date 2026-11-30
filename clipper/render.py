"""Renderer: turns checked clips into master clip packages.

For each clip from Claude's final pick (after ``check_final_pick``) it cuts the
source, reframes it to 9:16, burns in word-by-word captions, the hook card and
annotations, levels the loudness and encodes a 1080x1920 MP4. Next to the MP4
it writes the cover image, the post text for both platforms, and an edit
report. Every clip is ``pending``: a human approves it before anything posts.

    uv run python -m clipper.render --source video.mp4 --input input.json --answer answer.json

input.json holds ``source`` (title, creator, url, rights_status, license_type),
``lines`` (or Whisper ``segments``), ``candidates``, ``format`` and ``genre``,
and optionally ``niche``. Only sources with rights_status = approved are rendered.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from clipper import captions as cap
from clipper import prompt_library as pl
from clipper import reframe
from clipper.timeline import Timeline, build_timeline

REPO = Path(__file__).resolve().parent.parent
OUT_ROOT = REPO / "data" / "clips"
OUT_W, OUT_H = 1080, 1920
IMPLEMENTED_LAYOUTS = ("face_track", "center_crop", "blur_pad", "native_vertical")
HIGH_FPS_FORMATS = ("gameplay_facecam", "sports_broadcast")
MIN_FACE_SHARE = 0.1  # below this, face tracking gives way to a plain centre crop
ENCODE = [
    "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-maxrate", "12M", "-bufsize", "24M",
    "-profile:v", "high", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
    "-movflags", "+faststart",
]  # fmt: skip


class RenderError(RuntimeError):
    pass


def slug(text: str, limit: int = 40) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:limit] or "source"


def choose_layout(lib: pl.Library, requested: str, vertical: bool) -> tuple[str, list[str]]:
    """The layout to render: the requested one, or its fallbacks until one is built."""
    if vertical:
        return "native_vertical", ([] if requested == "native_vertical" else [f"{requested} → native_vertical (vertical source)"])
    notes, layout, seen = [], requested, set()
    while layout not in IMPLEMENTED_LAYOUTS:
        seen.add(layout)
        fallback = lib.layouts.get(layout, {}).get("fallback") or "center_crop"
        notes.append(f"{layout} → {fallback} (not built yet)")
        layout = fallback if fallback not in seen else "center_crop"
    return layout, notes


def crop_box(width: int, height: int) -> tuple[int, int]:
    """The largest 9:16 box that fits the source, in even pixels."""
    if width / height > 9 / 16:
        crop_h = height - height % 2
        return int(round(crop_h * 9 / 16 / 2) * 2), crop_h
    crop_w = width - width % 2
    return crop_w, min(height - height % 2, int(round(crop_w * 16 / 9 / 2) * 2))


def blur_pad_caption_margin(lib: pl.Library, caption_style: str, info: dict[str, Any]) -> int | None:
    """With blur_pad, seat captions in the band under the picture instead of across its edge."""
    style = lib.caption_styles.get(caption_style)
    if not style:
        return None
    picture_h = OUT_W * info["height"] / info["width"]
    band_top = (OUT_H + picture_h) / 2
    needed = style["max_lines"] * style["size_px"] * 1.2 + 12
    margin = int(OUT_H - band_top - needed)
    return max(margin, 430) if margin < style["margin_v_px"] else None


def punch_filter(intervals: list[tuple[float, float]], scale: float) -> str:
    """Cut-zoom to ``scale`` during the intervals, then back to 100 %."""
    if not intervals:
        return ""
    on = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in intervals)
    grow = f"(1+{scale - 1:.3f}*gt({on},0))"
    return (
        f"scale=w='trunc({OUT_W}*{grow}/2)*2':h='trunc({OUT_H}*{grow}/2)*2':eval=frame:flags=bicubic,"
        f"crop={OUT_W}:{OUT_H}:(iw-{OUT_W})/2:(ih-{OUT_H})/2"
    )


def punch_intervals(clip: dict[str, Any], timeline: Timeline) -> list[tuple[float, float]]:
    """Where each punch-in line plays, merged when they touch."""
    spans = sorted(span for n in clip.get("punch_in_lines") or [] if (span := timeline.main_play(n)))
    merged: list[tuple[float, float]] = []
    for start, end in spans:
        if merged and start - merged[-1][1] < 0.3:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    return merged


GRADES = {
    "none": "",
    "clean": "eq=contrast=1.05:saturation=1.08",
    "warm": "eq=contrast=1.05:saturation=1.06,colorbalance=rm=0.04:gm=0.01:bm=-0.04:rh=0.03:bh=-0.03",
    "cool": "eq=contrast=1.05:saturation=1.02,colorbalance=rm=-0.03:bm=0.04:bs=0.03",
    "cinematic": "eq=contrast=1.10:saturation=0.92,colorbalance=rs=-0.02:bs=0.05:rh=0.03:bh=-0.02,vignette=angle=PI/5,noise=alls=4:allf=t",
    "punchy": "eq=contrast=1.12:saturation=1.22,unsharp=5:5:0.5",
}
PUSH_IN = 0.06  # push_in grows the frame by this share over the whole clip
ZOOM_CUT = 0.08  # zoom_cuts: every other jump-cut piece is this much larger
SHAKE_S, SHAKE_PX, SHAKE_ROOM = 0.35, 12, 0.04  # a shake lasts SHAKE_S, moves SHAKE_PX, needs SHAKE_ROOM of extra zoom


def _on(intervals: list[tuple[float, float]]) -> str:
    return "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in intervals)


def motion_filter(lib: pl.Library, clip: dict[str, Any], timeline: Timeline, defaults: dict[str, Any]) -> str:
    """Grade, camera motion and impacts as one filter chain on the 1080x1920 frame (before the captions).

    The zoom at time t is the push-in times the largest of the zoom-cut,
    punch-in and impact zooms that are on, times a little extra room while a
    shake runs; the frame is scaled by it and cropped back to 1080x1920.
    """
    transform = defaults.get("transform") or {}
    motion = {"camera": transform.get("camera", "static"), "impact": [], "impact_lines": [], "text": transform.get("text", "fade")}
    motion.update(clip.get("motion") or {})
    grade = GRADES.get(motion.get("grade") or transform.get("grade", "none"), "")
    duration = max(timeline.duration, 0.1)
    base = f"(1+{PUSH_IN}*t/{duration:.3f})" if motion["camera"] == "push_in" else "1"

    steps = []
    if motion["camera"] == "zoom_cuts":
        mains = [seg for seg in timeline.segments if seg.kind == "main"]
        spans = [(seg.out_start, seg.out_end) for i, seg in enumerate(mains) if i % 2 == 1]
        if spans:
            steps.append(f"(1+{ZOOM_CUT}*gt({_on(spans)},0))")
    if defaults["punch_in"]["enabled"]:
        spans = punch_intervals(clip, timeline)
        if spans:
            steps.append(f"(1+{defaults['punch_in'].get('scale', 1.15) - 1:.3f}*gt({_on(spans)},0))")
    impact_spans = [span for n in motion["impact_lines"] if (span := timeline.main_play(n))]
    if "zoom" in motion["impact"] and impact_spans:
        steps.append(f"(1+0.150*gt({_on(impact_spans)},0))")
    shakes = [(a, min(a + SHAKE_S, duration)) for a, _ in impact_spans] if "shake" in motion["impact"] else []
    if motion["text"] == "slam":
        shakes.append((0.14, 0.14 + SHAKE_S))
    zoom = steps[0] if steps else "1"
    for step in steps[1:]:
        zoom = f"max({zoom},{step})"
    zoom = f"{base}*{zoom}"
    x, y = f"(iw-{OUT_W})/2", f"(ih-{OUT_H})/2"
    if shakes:
        on = _on(shakes)
        zoom += f"*(1+{SHAKE_ROOM}*gt({on},0))"
        x += f"+gt({on},0)*{SHAKE_PX}*sin(t*71)"
        y += f"+gt({on},0)*{SHAKE_PX}*cos(t*53)"
    parts = [grade] if grade else []
    if zoom != "1*1":
        parts.append(
            f"scale=w='trunc({OUT_W}*{zoom}/2)*2':h='trunc({OUT_H}*{zoom}/2)*2':eval=frame:flags=bicubic,"
            f"crop={OUT_W}:{OUT_H}:x='{x}':y='{y}'"
        )
    return ",".join(parts)


def build_filtergraph(
    timeline: Timeline,
    in_start: float,
    layout: str,
    info: dict[str, Any],
    fps: int,
    has_audio: bool,
    crop_path: reframe.CropPath | None,
    punch: str,
    with_captions: bool,
    audio_input: int = 0,
) -> str:
    """The ffmpeg filter graph: cut and join the segments, reframe, zoom, caption, level.

    ``audio_input`` is the ffmpeg input that carries the sound: 0 when it is in
    the video file, 1 when it is a separate stream (YouTube above 360p).
    """
    parts = []
    for k, seg in enumerate(timeline.segments):
        a, b = seg.src_start - in_start, seg.src_end - in_start
        parts.append(f"[0:v]trim=start={a:.3f}:end={b:.3f},setpts=PTS-STARTPTS[v{k}]")
        if has_audio:
            fade_out = max(seg.duration - 0.015, 0)
            parts.append(
                f"[{audio_input}:a]atrim=start={a:.3f}:end={b:.3f},asetpts=PTS-STARTPTS,"
                f"afade=t=in:st=0:d=0.012,afade=t=out:st={fade_out:.3f}:d=0.015[a{k}]"
            )
    n = len(timeline.segments)
    if has_audio:
        parts.append("".join(f"[v{k}][a{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    else:
        parts.append("".join(f"[v{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0[vc]")

    width, height = info["width"], info["height"]
    tail = ",".join(x for x in (punch, "subtitles=filename=captions.ass" + _fontsdir() if with_captions else "", "format=yuv420p") if x)
    if layout == "blur_pad":
        parts.append(f"[vc]fps={fps},split=2[bgsrc][fgsrc]")
        parts.append(
            "[bgsrc]scale=270:480:force_original_aspect_ratio=increase,crop=270:480,boxblur=10:2,"
            f"scale={OUT_W}:{OUT_H},colorchannelmixer=rr=0.5:gg=0.5:bb=0.5[bg]"
        )
        parts.append(f"[fgsrc]scale={OUT_W}:-2:flags=lanczos[fg]")
        parts.append(f"[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,{tail}[vout]")
    else:
        if layout == "native_vertical":
            frame = f"scale={OUT_W}:{OUT_H}:force_original_aspect_ratio=increase,crop={OUT_W}:{OUT_H}"
        elif layout == "face_track" and crop_path:
            x0 = crop_path.keyframes[0][1]
            frame = (
                f"sendcmd=f=crop.cmd,crop@track={crop_path.crop_w}:{crop_path.crop_h}:{x0}:{crop_path.crop_y},"
                f"scale={OUT_W}:{OUT_H}:flags=lanczos"
            )
            if crop_path.wide:  # shots too wide to crop: the whole frame with black bars, as the saved Reels do
                when = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in crop_path.wide)
                parts.append(f"[vc]fps={fps},split=2[vcrop][vwide]")
                parts.append(f"[vcrop]{frame},setsar=1[vc_c]")
                parts.append(f"[vwide]scale={OUT_W}:-2:flags=lanczos,pad={OUT_W}:{OUT_H}:(ow-iw)/2:(oh-ih)/2:black,setsar=1[vc_w]")
                parts.append(f"[vc_c][vc_w]overlay=0:0:enable='{when}',{tail}[vout]")
                frame = ""
        else:
            cw, ch = crop_box(width, height)
            frame = f"crop={cw}:{ch}:(iw-{cw})/2:(ih-{ch})/2,scale={OUT_W}:{OUT_H}:flags=lanczos"
        if frame:
            parts.append(f"[vc]fps={fps},{frame},setsar=1,{tail}[vout]")
    audio_in = "[ac]" if has_audio else "[1:a]"
    parts.append(f"{audio_in}loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,aformat=channel_layouts=stereo[aout]")
    return ";\n".join(parts)


def _fontsdir() -> str:
    return f":fontsdir={cap.FONT_DIR}" if cap.FONT_DIR.is_dir() and any(cap.FONT_DIR.iterdir()) else ""


def _run(cmd: list[str], cwd: Path) -> None:
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        tail = "\n".join(result.stderr.strip().splitlines()[-15:])
        raise RenderError(f"ffmpeg failed ({result.returncode}):\n{tail}")


def render_clip(
    lib: pl.Library,
    source_path: Path,
    source: dict[str, Any],
    clip: dict[str, Any],
    lines: list[dict[str, Any]],
    format_id: str,
    genre_id: str,
    out_dir: Path,
    niche_id: str | None = None,
    force_layout: str | None = None,
    info: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Render one checked clip into ``out_dir`` and return its edit report."""
    if source.get("rights_status") != "approved":
        raise PermissionError(f"rights_status is '{source.get('rights_status')}': only approved sources may be rendered")
    started = time.time()
    source_path = source_path if reframe.is_url(source_path) else Path(source_path).resolve()
    info = info or reframe.probe_video(source_path)
    vertical = info["width"] / info["height"] <= lib.taxonomy["classification"]["vertical_aspect_max"]
    defaults = pl.resolve_edit_defaults(lib, format_id, genre_id, niche_id, vertical)
    timeline = build_timeline(lib, clip, lines, defaults, info["duration"])
    if not timeline.segments:
        raise RenderError("the clip has no playable segments")
    out_dir.mkdir(parents=True, exist_ok=True)
    notes = list(timeline.notes)

    requested = force_layout or clip["layout"]
    layout, layout_notes = choose_layout(lib, requested, vertical)
    notes += layout_notes
    crop_path = None
    if layout == "face_track":
        params = {**lib.layouts["face_track"]["params"], "tightness": defaults.get("tightness", 1.0)}
        crop_path = reframe.face_crop_path(source_path, timeline.segments, info, params)
        if crop_path.face_share < MIN_FACE_SHARE and not crop_path.wide:  # wide shots are letterboxed, not lost
            notes.append(f"face_track → center_crop (a face was found in only {crop_path.face_share:.0%} of samples)")
            layout, crop_path = "center_crop", None
        else:
            (out_dir / "crop.cmd").write_text(reframe.sendcmd_text(crop_path), encoding="utf-8")

    caption_style = clip.get("caption_style") or defaults["caption_style"]
    margin = blur_pad_caption_margin(lib, caption_style, info) if layout == "blur_pad" else None
    ass, caption_notes = cap.build_ass(lib, clip, timeline, defaults, caption_style, caption_margin_v=margin)
    notes += caption_notes
    (out_dir / "captions.ass").write_text(ass, encoding="utf-8")

    punch = motion_filter(lib, clip, timeline, defaults)
    fps = 60 if (format_id in HIGH_FPS_FORMATS and info["fps"] >= 50) else 30

    in_start = max(0.0, min(s.src_start for s in timeline.segments) - 1.0)
    in_end = min(info["duration"] or float("inf"), max(s.src_end for s in timeline.segments) + 0.5)
    if in_end - in_start < 0.5:
        raise RenderError(
            f"the clip ({in_start + 1.0:.1f}-{max(s.src_end for s in timeline.segments):.1f} s) lies outside the video "
            f"({info['duration']:.1f} s long): the captions do not match this video file"
        )
    audio_link = info.get("audio_link")
    graph = build_filtergraph(
        timeline, in_start, layout, info, fps, info["has_audio"], crop_path, punch, True, audio_input=1 if audio_link else 0
    )
    (out_dir / "filtergraph.txt").write_text(graph, encoding="utf-8")
    ffmpeg = reframe.ffmpeg_path()
    cmd = [ffmpeg, "-y", "-v", "error", "-ss", f"{in_start:.3f}", "-t", f"{in_end - in_start:.3f}"]
    cmd += [*reframe.input_args(source_path), "-i", str(source_path)]
    if audio_link:  # the sound is a separate stream: read the same seconds from it
        cmd += ["-ss", f"{in_start:.3f}", "-t", f"{in_end - in_start:.3f}", *reframe.input_args(audio_link), "-i", audio_link]
    elif not info["has_audio"]:
        cmd += ["-f", "lavfi", "-t", f"{timeline.duration + 0.5:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
    cmd += ["-/filter_complex", "filtergraph.txt", "-map", "[vout]", "-map", "[aout]", "-r", str(fps), "-g", str(fps * 2)]
    cmd += ENCODE + ["-t", f"{timeline.duration:.3f}", "clip.mp4"]
    _run(cmd, out_dir)

    cover_s = min(lib.taxonomy["packaging"]["instagram_cover_ms"] / 1000, timeline.duration / 2)
    _run([ffmpeg, "-y", "-v", "error", "-ss", f"{cover_s:.3f}", "-i", "clip.mp4", "-frames:v", "1", "-q:v", "2", "cover.jpg"], out_dir)

    result = reframe.probe_video(out_dir / "clip.mp4")
    problems = []
    if (result["width"], result["height"]) != (OUT_W, OUT_H):
        problems.append(f"output is {result['width']}x{result['height']}, expected {OUT_W}x{OUT_H}")
    if abs(result["duration"] - timeline.duration) > 0.25:
        problems.append(f"output lasts {result['duration']:.2f} s, the timeline {timeline.duration:.2f} s")
    if not result["has_audio"]:
        problems.append("output has no audio")

    post = pl.assemble_post(lib, clip, source, niche_id=niche_id, genre_id=genre_id)
    (out_dir / "post.json").write_text(json.dumps(post, indent=2, ensure_ascii=False), encoding="utf-8")
    report = {
        "approval_status": "pending",
        "rendered_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "render_seconds": round(time.time() - started, 1),
        "source": {k: source.get(k) for k in ("title", "creator", "url", "license_type", "rights_status")},
        "format": format_id,
        "genre": genre_id,
        "niche": niche_id,
        "clip": {k: v for k, v in clip.items() if k not in ("why",)},
        "why": clip.get("why"),
        "layout": {"requested": requested, "used": layout},
        "face_tracking": (
            {
                "detector": crop_path.detector,
                "face_share": round(crop_path.face_share, 2),
                "keyframes": len(crop_path.keyframes),
                "letterboxed": crop_path.wide,
            }
            if crop_path
            else None
        ),
        "caption_style": caption_style,
        "story": clip.get("story"),
        "motion": clip.get("motion"),
        "fps": fps,
        "timeline": timeline.as_dict(),
        "output": {"width": result["width"], "height": result["height"], "duration_s": round(result["duration"], 3), "fps": fps},
        "notes": notes,
        "problems": problems,
        "files": ["clip.mp4", "cover.jpg", "post.json", "captions.ass"] + (["crop.cmd"] if crop_path else []),
    }
    (out_dir / "edit.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def render_answer(
    lib: pl.Library,
    source_path: Path,
    data: dict[str, Any],
    answer: dict[str, Any],
    out_root: Path,
    only: list[int] | None = None,
    force_layout: str | None = None,
) -> list[dict[str, Any]]:
    """Check Claude's answer, then render every clip it passes (or the ones in ``only``)."""
    source = data["source"]
    lines = data.get("lines") or pl.lines_from_segments(lib, data["segments"])
    niche_id = data.get("niche")
    result = pl.check_final_pick(
        lib, answer, lines, data["candidates"], data["format"], data["genre"],
        second_genre_id=data.get("second_genre"), niche_id=niche_id,
    )  # fmt: skip
    if result["errors"]:
        raise RenderError("the answer did not pass the check:\n" + "\n".join(f"- {e}" for e in result["errors"]))
    info = reframe.probe_video(source_path)
    reports = []
    for index, clip in enumerate(result["clips"], 1):
        if only and index not in only:
            continue
        out_dir = out_root / f"clip_{index:02d}"
        if out_dir.exists():
            shutil.rmtree(out_dir)
        report = render_clip(lib, source_path, source, clip, lines, data["format"], data["genre"], out_dir, niche_id, force_layout, info)
        report["warnings_from_check"] = result["warnings"]
        reports.append(report)
    return reports


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m clipper.render", description=__doc__.split("\n\n")[0])
    parser.add_argument("--source", required=True, help="the source video: a link (read directly, never saved) or a local file")
    parser.add_argument("--input", required=True, help="JSON with source, lines or segments, candidates, format, genre (and niche)")
    parser.add_argument("--answer", required=True, help="Claude's final-pick answer")
    parser.add_argument("--clips", help="comma-separated clip numbers to render (default: all)")
    parser.add_argument("--layout", choices=IMPLEMENTED_LAYOUTS, help="force a layout for every clip")
    parser.add_argument("--out", help="output folder (default: data/clips/<source title>)")
    args = parser.parse_args(argv)
    lib = pl.load_library()
    with open(args.input, encoding="utf-8") as handle:
        data = json.load(handle)
    with open(args.answer, encoding="utf-8") as handle:
        answer = pl.parse_json(handle.read())
    out_root = Path(args.out) if args.out else OUT_ROOT / slug(data["source"].get("title", "source"))
    only = [int(x) for x in args.clips.split(",")] if args.clips else None
    try:
        source = args.source if reframe.is_url(args.source) else Path(args.source)
        reports = render_answer(lib, source, data, answer, out_root, only, args.layout)
    except (RenderError, PermissionError) as exc:
        print(f"ERROR  {exc}", file=sys.stderr)
        return 1
    for i, report in enumerate(reports, 1):
        status = "OK" if not report["problems"] else "PROBLEMS: " + "; ".join(report["problems"])
        print(
            f"clip {i}: {report['output']['duration_s']:.1f} s, layout {report['layout']['used']}, "
            f"rendered in {report['render_seconds']} s  {status}"
        )
        for note in report["notes"]:
            print(f"   note: {note}")
    print(f"packages in {out_root}")
    return 0 if all(not r["problems"] for r in reports) else 1


if __name__ == "__main__":
    raise SystemExit(main())
