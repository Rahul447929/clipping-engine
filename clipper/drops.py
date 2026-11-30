"""Music drops: clips of the moments a drop lands and the crowd goes off. No AI calls, no text.

For music, concerts and DJ sets the moment is in the sound and the picture, not
in the words, so this mode listens and looks instead of reading:

  1. Listen. ffmpeg reads the whole soundtrack from the link (nothing is
     saved) and splits it into deep bass and the upper band. A drop is where
     the bass slams back in after a build or breakdown; the upper band rises
     with crowd noise and energy.
  2. Look. For the strongest drops, a few small frames around the drop show
     how much the crowd moves and where on screen the action is.
  3. Rank and cut. The best 10-15 drops that do not overlap become 15-20 s
     clips: a few seconds of build, then the drop and the crowd. Each is
     cropped to the action (or, when the crowd moves across the whole frame,
     shown full width with black bars, so the size of it shows), given a light colour lift and levelled loudness,
     with no hook and no text: the drop is the hook.

    uv run python -m clipper.clip LINK --mode drops --niche music_live
"""

from __future__ import annotations

import itertools
import json
import subprocess
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from clipper import prompt_library as pl
from clipper import reframe, render

RATE = 4000  # samples a second: enough for bass (<150 Hz) and the crowd band's energy
HOP_S = 0.25  # one measurement every quarter second
BEFORE_S = (8.0, 1.0)  # the stretch before a drop: from 8 s to 1 s earlier
AFTER_S = 4.0  # the stretch after it
MIN_GAP_S = 25.0  # two clips never start closer than this
PRE_S = 5.0  # seconds of build kept before the drop
POST_S = 14.0  # seconds of drop and crowd after it


@dataclass
class Drop:
    at: float  # seconds into the source
    bass_jump_db: float
    crowd_db: float
    motion: float = 0.0
    brightness: float = 0.0
    centre_x: float = 0.5  # where the action is, 0 = left edge, 1 = right edge
    spread: float = 0.0  # how widely the movement spreads across the frame: 0 = one spot, about 0.29 = evenly everywhere
    score: float = 0.0


# ---------------------------------------------------------------------------
# Listening
# ---------------------------------------------------------------------------


def band_levels(audio: str | Path) -> tuple[Any, Any]:
    """Bass and upper-band loudness (dB) every HOP_S seconds across the whole soundtrack."""
    import numpy as np

    graph = (
        f"[0:a]aresample={RATE},pan=mono|c0=0.5*c0+0.5*c1,asplit=2[a][b];"
        "[a]lowpass=f=150,lowpass=f=150[bass];[b]highpass=f=400[high];[bass][high]amerge=inputs=2[out]"
    )
    cmd = [reframe.ffmpeg_path(), "-v", "error", *reframe.input_args(audio), "-i", str(audio), "-vn",
           "-filter_complex", graph, "-map", "[out]", "-f", "s16le", "-ac", "2", "-"]  # fmt: skip
    hop = int(RATE * HOP_S)
    bass, high = [], []
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        assert proc.stdout is not None
        while chunk := proc.stdout.read(hop * 2 * 2 * 400):  # about 100 s at a time
            samples = np.frombuffer(chunk[: len(chunk) - len(chunk) % 4], dtype=np.int16).reshape(-1, 2).astype(np.float32)
            frames = len(samples) // hop
            if not frames:
                continue
            framed = samples[: frames * hop].reshape(frames, hop, 2)
            rms = np.sqrt((framed**2).mean(axis=1)) + 1e-3
            bass.append(20 * np.log10(rms[:, 0]))
            high.append(20 * np.log10(rms[:, 1]))
    if not bass:
        raise ValueError("no sound could be read from this link")
    return np.concatenate(bass), np.concatenate(high)


def _smooth(values: Any, seconds: float) -> Any:
    import numpy as np

    width = max(1, int(seconds / HOP_S))
    return np.convolve(values, np.ones(width) / width, mode="same")


def find_drops(bass: Any, high: Any, limit: int = 45) -> list[Drop]:
    """Moments where the bass jumps back after a quieter stretch, loudest first, never closer than MIN_GAP_S."""
    import numpy as np

    bass, high = _smooth(bass, 1.0), _smooth(high, 1.0)
    n = len(bass)
    b0, b1, a1 = int(BEFORE_S[0] / HOP_S), int(BEFORE_S[1] / HOP_S), int(AFTER_S / HOP_S)
    loud_bar = np.percentile(bass, 60)
    high_median = np.median(high)
    found: list[Drop] = []
    for i in range(b0, n - a1):
        before = bass[i - b0 : i - b1].mean()
        after = bass[i : i + a1].mean()
        jump = after - before
        if jump < 3.0 or after < loud_bar:
            continue
        crowd = float(high[i : i + a1].mean() - high_median)
        found.append(Drop(at=round(i * HOP_S, 2), bass_jump_db=round(float(jump), 2), crowd_db=round(crowd, 2)))
    found.sort(key=lambda d: d.bass_jump_db + 0.5 * d.crowd_db, reverse=True)
    picked: list[Drop] = []
    for drop in found:
        if all(abs(drop.at - other.at) >= MIN_GAP_S for other in picked):
            picked.append(drop)
        if len(picked) >= limit:
            break
    return picked


# ---------------------------------------------------------------------------
# Looking
# ---------------------------------------------------------------------------


def look(video: str | Path, info: dict[str, Any], drop: Drop) -> Drop:
    """Crowd motion, brightness and where the action is, from a few small frames just after the drop."""
    import numpy as np

    frames = [reframe.grab_frame(video, drop.at + t, info, width=320) for t in (0.5, 1.5, 2.5, 3.5)]
    frames = [f.astype(np.float32).mean(axis=2) for f in frames if f is not None]
    if len(frames) < 2:
        return drop
    diffs = [np.abs(b - a) for a, b in itertools.pairwise(frames)]
    motion = float(np.mean([d.mean() for d in diffs]))
    columns = np.sum([d.sum(axis=0) for d in diffs], axis=0)
    centre = float((columns * np.arange(len(columns))).sum() / max(columns.sum(), 1e-6) / len(columns))
    weights = columns / max(columns.sum(), 1e-6)
    spread = float(np.sqrt((weights * (np.arange(len(columns)) / len(columns) - centre) ** 2).sum()))
    drop.motion, drop.brightness, drop.centre_x = round(motion, 2), round(float(np.mean(frames)), 1), round(centre, 3)
    drop.spread = round(spread, 3)
    return drop


def rank(drops: list[Drop]) -> list[Drop]:
    """Score each drop on bass jump, crowd noise and crowd motion (each against the others); dark frames lose."""
    import numpy as np

    if not drops:
        return []

    def z(values: list[float]) -> Any:
        arr = np.array(values, dtype=float)
        return (arr - arr.mean()) / (arr.std() or 1.0)

    scores = z([d.bass_jump_db for d in drops]) + 0.7 * z([d.crowd_db for d in drops]) + z([d.motion for d in drops])
    for drop, score in zip(drops, scores, strict=True):
        drop.score = round(float(score) - (1.5 if drop.brightness and drop.brightness < 25 else 0.0), 3)
    return sorted(drops, key=lambda d: d.score, reverse=True)


# ---------------------------------------------------------------------------
# Cutting
# ---------------------------------------------------------------------------


WIDE_SPREAD = 0.2  # movement spread wider than this is a crowd or a stage: show it full width (letterbox), not a crop


def letterboxed(info: dict[str, Any], drop: Drop) -> bool:
    """Keep a wide shot wide: a landscape source whose movement spreads across the frame."""
    return info["width"] / info["height"] > 1.2 and drop.spread >= WIDE_SPREAD


def crop_x(info: dict[str, Any], centre: float) -> tuple[int, int, int]:
    """A 9:16 window around the action: (width, height, left edge)."""
    width, height = info["width"], info["height"]
    if width / height <= 9 / 16:
        return width, height, 0
    cw = int(height * 9 / 16) // 2 * 2
    left = int(min(max(centre * width - cw / 2, 0), width - cw))
    return cw, height, left


def cut(video: str | Path, audio: str | Path | None, info: dict[str, Any], drop: Drop, out_dir: Path) -> dict[str, Any]:
    """Render one drop clip: build, drop, crowd; cropped, lifted, levelled. No text."""
    start = max(0.0, drop.at - PRE_S)
    end = min(info["duration"], drop.at + POST_S)
    seconds = end - start
    cw, ch, left = crop_x(info, drop.centre_x)
    wide = letterboxed(info, drop)
    frame = (
        f"scale={render.OUT_W}:-2:flags=lanczos,pad={render.OUT_W}:{render.OUT_H}:(ow-iw)/2:(oh-ih)/2:black"
        if wide
        else f"crop={cw}:{ch}:{left}:0,scale={render.OUT_W}:{render.OUT_H}:flags=lanczos"
    )
    fade_out = max(seconds - 0.4, 0)
    video_filter = (
        f"{frame},setsar=1,"
        "eq=contrast=1.08:saturation=1.18:brightness=0.02,fps=30,format=yuv420p,"
        f"fade=t=in:st=0:d=0.15,fade=t=out:st={fade_out:.2f}:d=0.4"
    )
    audio_input = 1 if audio else 0
    audio_filter = (
        f"[{audio_input}:a]loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=in:st=0:d=0.2,afade=t=out:st={fade_out:.2f}:d=0.4,aresample=48000[aout]"
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    ffmpeg = reframe.ffmpeg_path()
    cmd = [ffmpeg, "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{seconds:.3f}", *reframe.input_args(video), "-i", str(video)]
    if audio:
        cmd += ["-ss", f"{start:.3f}", "-t", f"{seconds:.3f}", *reframe.input_args(audio), "-i", str(audio)]
    cmd += ["-filter_complex", f"[0:v]{video_filter}[vout];{audio_filter}", "-map", "[vout]", "-map", "[aout]"]
    cmd += [*render.ENCODE, "-t", f"{seconds:.3f}", "clip.mp4"]
    result = subprocess.run(cmd, cwd=out_dir, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        raise render.RenderError("ffmpeg failed:\n" + "\n".join(result.stderr.strip().splitlines()[-10:]))
    cover_at = min(PRE_S + 1.0, seconds / 2)
    subprocess.run([ffmpeg, "-y", "-v", "error", "-ss", f"{cover_at:.2f}", "-i", "clip.mp4", "-frames:v", "1", "-q:v", "2", "cover.jpg"],
                   cwd=out_dir, capture_output=True, check=False)  # fmt: skip
    return {
        "start": round(start, 2),
        "end": round(end, 2),
        "seconds": round(seconds, 2),
        "crop": None if wide else [cw, ch, left],
        "framing": "letterbox" if wide else "crop",
    }


def clock(seconds: float) -> str:
    hours, rest = divmod(int(seconds), 3600)
    return f"{hours}:{rest // 60:02d}:{rest % 60:02d}" if hours else f"{rest // 60}:{rest % 60:02d}"


def run(
    video: str,
    audio: str | None,
    source: dict[str, Any],
    out_dir: Path,
    niche_id: str | None = None,
    count: int = 12,
    say=print,
) -> dict[str, Any]:
    """Find the drops, cut the best `count`, and write the run folder the Eyes page reads."""
    if source.get("rights_status") != "approved" or not str(source.get("rights_proof") or "").strip():
        raise PermissionError("only sources with rights_status = approved and recorded rights proof may be clipped")
    lib = pl.load_library()
    started = time.time()
    info = reframe.probe_video(video)
    say(f"video: {info['duration'] / 60:.0f} min, {info['width']}x{info['height']}")
    say("listening to the whole soundtrack for drops and crowd noise")
    bass, high = band_levels(audio or video)
    drops = find_drops(bass, high, limit=max(count * 3, 20))
    say(f"heard {len(drops)} drops; looking at the crowd around each")
    for i, drop in enumerate(drops, 1):
        look(video, info, drop)
        if i % 10 == 0:
            say(f"looked at {i} of {len(drops)}")
    best = rank(drops)[:count]
    best.sort(key=lambda d: d.at)
    ranks = {id(d): r for r, d in enumerate(sorted(best, key=lambda d: d.score, reverse=True), 1)}
    clips = []
    for index, drop in enumerate(best, 1):
        say(f"cutting clip {index} of {len(best)} (drop at {clock(drop.at)})")
        folder = out_dir / f"clip_{index:02d}"
        cut_info = cut(video, audio, info, drop, folder)
        reason = (
            f"Drop at {clock(drop.at)}: the bass jumps {drop.bass_jump_db:.1f} dB after a quieter stretch, "
            f"crowd energy {drop.crowd_db:+.1f} dB, crowd motion {drop.motion:.1f}."
        )
        title = f"{source.get('title') or 'Live set'}"[:80]
        post = pl.assemble_post(
            lib, {"title": title, "caption": f"The drop at {clock(drop.at)} 🔊", "hashtags": []}, source, niche_id=niche_id,
            genre_id="music_dance",
        )  # fmt: skip
        post["alternates"] = {"hook_cards": [], "questions": []}
        (folder / "post.json").write_text(json.dumps(post, indent=2, ensure_ascii=False), encoding="utf-8")
        edit = {"mode": "drops", "clip": {"hook_card": "", "drop_at": drop.at}, "cut": cut_info, "drop": drop.__dict__}
        (folder / "edit.json").write_text(json.dumps(edit, indent=2), encoding="utf-8")
        card = {"reason": reason, "scores": {"bass_jump_db": drop.bass_jump_db, "crowd_db": drop.crowd_db, "motion": drop.motion},
                "approval_status": "pending", "assigned_channel": None}  # fmt: skip
        (folder / "judge.json").write_text(json.dumps(card, indent=2), encoding="utf-8")
        clips.append({
            "folder": folder.name, "rank": ranks[id(drop)], "route": ["instagram", "youtube"], "totals": {},
            "output": {"duration_s": cut_info["seconds"]}, "notes": [reason], "problems": [], "excerpt": None,
        })  # fmt: skip
    summary = {
        "stage": "done",
        "mode": "drops",
        "finished_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "seconds": round(time.time() - started, 1),
        "source": {k: source.get(k) for k in ("title", "creator", "url", "license_type", "rights_status", "rights_proof")},
        "niche": niche_id,
        "classification": {"format": "live performance", "genre": "music_dance", "format_confidence": "rule", "genre_confidence": "rule"},
        "first_set": [{"id": f"d{i:02d}", "at": d.at} for i, d in enumerate(drops, 1)],
        "judge": {
            "kept": [c["folder"] for c in clips],
            "cards": {},
            "comparison": f"{len(drops)} drops heard; kept the {len(best)} with the biggest bass jump, crowd noise and crowd motion.",
        },
        "shortlist_notes": [f"drops heard: {len(drops)}", f"kept: {len(best)}"],
        "model_calls": [],
        "video_link": None,
        "page_url": source.get("url"),
        "clips": clips,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "run.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return summary
