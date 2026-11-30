"""Reframing to 9:16: video probing, face detection and the face-tracking crop path.

Face detection uses MediaPipe when its face model file is present
(``clipper/models/blaze_face_short_range.tflite``), and otherwise the face
detector that ships inside OpenCV, so tracking works without any download.
"""

from __future__ import annotations

import itertools
import json
import math
import os
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

MODEL_DIR = Path(__file__).resolve().parent / "models"
MEDIAPIPE_MODEL = MODEL_DIR / "blaze_face_short_range.tflite"
FULL_FFMPEG = "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg"
SAMPLE_FPS = 4
LOST_FACE_SAMPLES = 3  # after this many samples with no face, the camera drifts to the centre
SAMPLE_WIDTH = 640


_HEADERS: dict[str, dict[str, str]] = {}  # link -> request headers it must be read with (YouTube streams)


def is_url(source: str | Path) -> bool:
    return str(source).startswith(("http://", "https://"))


def use_headers(url: str, headers: dict[str, str]) -> None:
    """Read this link with these headers from now on (YouTube refuses its stream links without them)."""
    _HEADERS[str(url)] = dict(headers)


def input_args(source: str | Path) -> list[str]:
    """Options placed before ``-i``: reconnect and time out cleanly when reading a link."""
    if not is_url(source):
        return []
    args = ["-reconnect", "1", "-reconnect_on_network_error", "1", "-reconnect_delay_max", "5", "-rw_timeout", "20000000"]
    headers = _HEADERS.get(str(source)) or {}
    agent = next((v for k, v in headers.items() if k.lower() == "user-agent"), None)
    rest = "".join(f"{k}: {v}\r\n" for k, v in headers.items() if k.lower() != "user-agent")
    if agent:
        args += ["-user_agent", agent]
    if rest:
        args += ["-headers", rest]
    return args


def ffmpeg_path() -> str:
    """The ffmpeg to use: $CLIPPER_FFMPEG, else Homebrew's ffmpeg-full, else the one on PATH."""
    for candidate in (os.environ.get("CLIPPER_FFMPEG"), FULL_FFMPEG, shutil.which("ffmpeg")):
        if candidate and Path(candidate).exists():
            return candidate
    raise FileNotFoundError("ffmpeg not found. Install it with: brew install ffmpeg-full")


def ffprobe_path() -> str:
    ffmpeg = Path(ffmpeg_path())
    probe = ffmpeg.with_name("ffprobe")
    return str(probe) if probe.exists() else (shutil.which("ffprobe") or "ffprobe")


def probe_video(path: str | Path) -> dict[str, Any]:
    """Width, height, duration, frame rate and audio presence of a video file."""
    out = subprocess.run(
        [ffprobe_path(), "-v", "error", *input_args(path), "-print_format", "json", "-show_streams", "-show_format", str(path)],
        capture_output=True,
        text=True,
        check=True,
    )
    info = json.loads(out.stdout)
    video = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    if video is None:
        raise ValueError(f"{path} has no video stream")
    width, height = int(video["width"]), int(video["height"])
    rotation = 0
    for side in video.get("side_data_list", []):
        if "rotation" in side:
            rotation = abs(int(side["rotation"])) % 180
    if rotation == 90:
        width, height = height, width
    num, den = (video.get("avg_frame_rate") or "30/1").split("/")
    fps = float(num) / float(den) if float(den) else 30.0
    return {
        "width": width,
        "height": height,
        "duration": float(info["format"].get("duration") or video.get("duration") or 0),
        "fps": fps,
        "has_audio": any(s["codec_type"] == "audio" for s in info["streams"]),
    }


# ---------------------------------------------------------------- face detection


@dataclass
class Face:
    cx: float  # centre, as a share of the frame width / height
    cy: float
    w: float  # size, as a share of the frame width / height
    h: float
    score: float = 1.0


class FaceDetector:
    """MediaPipe if its model is available, else OpenCV's bundled detector."""

    def __init__(self) -> None:
        import cv2

        self.cv2 = cv2
        self.kind = "opencv-haar"
        self._mp = None
        if MEDIAPIPE_MODEL.exists():
            try:
                import mediapipe as mp
                from mediapipe.tasks.python import BaseOptions, vision

                options = vision.FaceDetectorOptions(
                    base_options=BaseOptions(model_asset_path=str(MEDIAPIPE_MODEL)), min_detection_confidence=0.5
                )
                self._mp = (mp, vision.FaceDetector.create_from_options(options))
                self.kind = "mediapipe"
            except Exception:  # noqa: BLE001  (fall back to OpenCV on any MediaPipe problem)
                self._mp = None
        if self._mp is None:
            self._haar = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml"))

    def detect(self, rgb: Any) -> list[Face]:
        height, width = rgb.shape[:2]
        if self._mp:
            mp, detector = self._mp
            result = detector.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
            faces = []
            for det in result.detections:
                box = det.bounding_box
                faces.append(
                    Face(
                        (box.origin_x + box.width / 2) / width,
                        (box.origin_y + box.height / 2) / height,
                        box.width / width,
                        box.height / height,
                        det.categories[0].score if det.categories else 1.0,
                    )
                )
            return faces
        gray = self.cv2.cvtColor(rgb, self.cv2.COLOR_RGB2GRAY)
        side = max(24, int(min(width, height) * 0.06))
        boxes = self._haar.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=6, minSize=(side, side))
        return [Face((x + w / 2) / width, (y + h / 2) / height, w / width, h / height) for (x, y, w, h) in boxes]


def sample_frames(
    source: str | Path,
    src_start: float,
    src_end: float,
    fps: int = SAMPLE_FPS,
    width: int = SAMPLE_WIDTH,
    info: dict[str, Any] | None = None,
):
    """Yield (source time, RGB frame) at ``fps`` between two source times, small and fast."""
    import numpy as np

    info = info or probe_video(source)
    height = int(round(info["height"] * width / info["width"] / 2) * 2)
    cmd = [
        ffmpeg_path(),
        "-v",
        "error",
        "-ss",
        f"{src_start:.3f}",
        "-t",
        f"{max(src_end - src_start, 0.05):.3f}",
        *input_args(source),
        "-i",
        str(source),
        "-vf",
        f"fps={fps},scale={width}:{height}",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-",
    ]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    size = width * height * 3
    index = 0
    try:
        while True:
            raw = proc.stdout.read(size)
            if len(raw) < size:
                break
            yield src_start + (index + 0.5) / fps, np.frombuffer(raw, dtype=np.uint8).reshape(height, width, 3)
            index += 1
    finally:
        proc.stdout.close()
        proc.wait()


# ---------------------------------------------------------------- the crop path


@dataclass
class CropPath:
    crop_w: int
    crop_h: int
    keyframes: list[tuple[float, int]]  # (output time, crop x in source pixels)
    face_share: float  # share of samples where a face was found
    detector: str
    notes: list[str] = field(default_factory=list)
    crop_y: int = 0  # top of the crop window (non-zero when framing tighter than full height)
    wide: list[tuple[float, float]] = field(default_factory=list)  # output times shown full width (letterboxed), not cropped


def choose_face(faces: list[Face], previous_cx: float | None) -> Face | None:
    """The main face: the biggest, unless a similar-sized face is where we were looking."""
    if not faces:
        return None
    biggest = max(faces, key=lambda f: f.w * f.h)
    if previous_cx is None:
        return biggest
    contenders = [f for f in faces if f.w * f.h >= 0.5 * biggest.w * biggest.h]
    return min(contenders, key=lambda f: abs(f.cx - previous_cx))


def confirm_faces(raw: list[tuple[float, float | None, bool]], src_w: int) -> list[tuple[float, float | None, bool]]:
    """Keep a detection only if a neighbouring sample saw a face in the same place.

    The detector bundled with OpenCV sometimes sees faces in round shapes and
    textures for a single frame; a real face stays put for at least two samples.
    """
    confirmed = []
    for i, (t, cx, new_segment) in enumerate(raw):
        ok = False
        if cx is not None:
            for j in (i - 1, i + 1):
                if 0 <= j < len(raw) and raw[j][1] is not None and abs(raw[j][1] - cx) < 0.1 * src_w:
                    ok = True
        confirmed.append((t, cx if ok else None, new_segment))
    return confirmed


def smooth_path(
    samples: list[tuple[float, float | None, bool]],
    src_w: int,
    crop_w: int,
    smoothing_s: float,
    dead_zone_pct: float,
) -> list[tuple[float, int]]:
    """Turn per-sample face centres into a calm camera path.

    ``samples`` is (output time, face centre in source pixels or None, starts
    a new segment). The camera ignores small moves (dead zone), follows larger
    ones smoothly, holds briefly when the face is lost and then drifts back to
    the centre (b-roll, cutaways), and cuts (no pan) at a hard cut or when the
    subject jumps across the frame.
    """
    max_x = max(src_w - crop_w, 0)
    first = next((cx for _, cx, _ in samples if cx is not None), src_w / 2)
    centre = first
    target_prev = first
    path: list[tuple[float, int]] = []
    last_t = None
    missing = 0
    for i, (t, cx, new_segment) in enumerate(samples):
        missing = 0 if cx is not None else missing + 1
        if cx is not None:
            target = cx
        elif missing >= LOST_FACE_SAMPLES:
            target = src_w / 2  # nobody on screen: frame the middle
        else:
            target = target_prev
        jump = abs(target - centre) > 0.25 * src_w
        persists = i + 1 < len(samples) and samples[i + 1][1] is not None and abs(samples[i + 1][1] - target) < 0.1 * src_w
        if new_segment and abs(target - centre) > 0.08 * src_w or (jump and persists):
            centre = target  # a cut: jump, never pan across the frame
        elif abs(target - centre) > dead_zone_pct / 100 * crop_w:
            dt = (t - last_t) if last_t is not None else 0.0
            alpha = 1 - math.exp(-dt / smoothing_s) if smoothing_s > 0 else 1.0
            centre += alpha * (target - centre)
        target_prev = target
        last_t = t
        x = int(round(min(max(centre - crop_w / 2, 0), max_x) / 2) * 2)
        path.append((t, x))
    return path


def face_crop_path(
    source: str | Path,
    segments: list[Any],
    info: dict[str, Any],
    params: dict[str, Any],
    fps_out: int = 30,
) -> CropPath:
    """Track the main face through the clip's segments and return the crop path.

    With ``params["lock"] == "shot"`` (the default, see layouts.yaml) the camera is fixed per shot instead:
    see ``locked_crop_path``.

    ``params["tightness"]`` above 1 frames tighter than the full height (faces
    fill more of the frame, as in the most-shared podcast clips); the window
    then sits at a fixed height chosen from where the face usually is.
    """
    if params.get("lock") == "shot":
        return locked_crop_path(source, segments, info, params, fps_out)
    src_w, src_h = info["width"], info["height"]
    tightness = max(1.0, float(params.get("tightness", 1.0)))
    crop_h = int(src_h / tightness) // 2 * 2
    crop_w = min(src_w, int(round(crop_h * 9 / 16 / 2) * 2))
    crop_h = min(crop_h, int(round(crop_w * 16 / 9 / 2) * 2))
    detector = FaceDetector()
    samples: list[tuple[float, float | None, bool]] = []
    found = total = 0
    previous: float | None = None
    raw: list[tuple[float, float | None, bool]] = []
    heights: list[float | None] = []
    for seg in segments:
        first = True
        for src_t, frame in sample_frames(source, seg.src_start, seg.src_end, info=info):
            face = choose_face(detector.detect(frame), previous)
            if face:
                previous = face.cx
            raw.append((seg.out_start + (src_t - seg.src_start), face.cx * src_w if face else None, first))
            heights.append(face.cy * src_h if face else None)
            first = False
    samples = confirm_faces(raw, src_w)
    face_y = sorted(h for h, (_, cx, _) in zip(heights, samples, strict=True) if h is not None and cx is not None)
    crop_y = 0
    if crop_h < src_h:
        centre_y = face_y[len(face_y) // 2] if face_y else src_h * 0.4
        crop_y = int(min(max(centre_y - crop_h * 0.4, 0), src_h - crop_h)) // 2 * 2
    total = len(samples)
    found = sum(1 for _, cx, _ in samples if cx is not None)
    share = found / total if total else 0.0
    path = smooth_path(samples, src_w, crop_w, params.get("smoothing_s", 0.6), params.get("dead_zone_pct", 8))
    # Densify to the output frame rate: linear within a segment, a clean jump at each cut.
    cut_times = [seg.out_start for seg in segments[1:]]
    keyframes: list[tuple[float, int]] = []
    for (t0, x0), (t1, x1) in itertools.pairwise(path):
        is_cut = any(t0 < c <= t1 for c in cut_times)
        steps = max(1, int((t1 - t0) * fps_out))
        for k in range(steps):
            t = t0 + k / fps_out
            x = x0 if is_cut else x0 + (x1 - x0) * k / steps
            keyframes.append((round(t, 3), int(round(x / 2) * 2)))
    if path:
        keyframes.append((round(path[-1][0], 3), path[-1][1]))
    compact = [kf for i, kf in enumerate(keyframes) if i == 0 or kf[1] != keyframes[i - 1][1]]
    return CropPath(crop_w, crop_h, compact or [(0.0, (src_w - crop_w) // 2)], share, detector.kind, crop_y=crop_y)


SHOT_CUT_DIFF = 28.0  # mean grey-level change between two samples (0-255) that means the source cut to another camera
SAME_FACE = 0.08  # faces this close (share of the width) are the same person within a shot
MIN_FACE_W = 0.05  # smaller "faces" are detector noise (bottles, lamps, textures)


def find_shots(times: list[float], frames: list[Any], new_segment: list[bool]) -> list[int]:
    """Indexes where a new camera shot starts: our own edit points, and cuts in the source (a big picture change)."""
    import numpy as np

    starts = [0] if times else []
    grey = [f.astype(np.float32).mean(axis=2) for f in frames]
    for i in range(1, len(times)):
        if new_segment[i] or float(np.abs(grey[i] - grey[i - 1]).mean()) > SHOT_CUT_DIFF:
            starts.append(i)
    return starts


def speaker_in_shot(faces: list[list[Face]], frames: list[Any]) -> float | None:
    """Where the speaker sits in one shot (centre x as a share of the width), or None when no face holds.

    Faces are grouped by position. With one person, it is them. With several, it is whoever's mouth
    moves most (the lower half of the face box changes most between samples), so the frame holds on
    the one talking, not the one listening.
    """
    import numpy as np

    groups: list[dict[str, Any]] = []
    for i, found in enumerate(faces):
        for face in found:
            if face.w < MIN_FACE_W:
                continue
            group = next((g for g in groups if abs(g["cx"] - face.cx) < SAME_FACE), None)
            if group is None:
                group = {"cx": face.cx, "hits": [], "talk": []}
                groups.append(group)
            group["hits"].append((i, face))
    if not groups:
        return None
    steady = [g for g in groups if len(g["hits"]) >= max(2, len(faces) // 3)]
    if not steady:  # nothing held its place through the shot: not a face we can trust
        return None
    if len(steady) == 1:
        return float(np.median([f.cx for _, f in steady[0]["hits"]]))
    for group in steady:
        moves = []
        for (i, a), (j, _b) in itertools.pairwise(group["hits"]):
            if j != i + 1:
                continue
            h, w = frames[i].shape[:2]
            x0, x1 = int((a.cx - a.w / 2) * w), int((a.cx + a.w / 2) * w)
            y0, y1 = int(a.cy * h), int((a.cy + a.h / 2) * h)  # the lower half of the face: the mouth
            if x1 - x0 < 4 or y1 - y0 < 4:
                continue
            before = frames[i][max(y0, 0) : y1, max(x0, 0) : x1].astype(np.float32)
            after = frames[j][max(y0, 0) : y1, max(x0, 0) : x1].astype(np.float32)
            moves.append(float(np.abs(after - before).mean()))
        group["talk"] = float(np.mean(moves)) if moves else 0.0
    best = max(steady, key=lambda g: g["talk"])
    return float(np.median([f.cx for _, f in best["hits"]]))


def shot_is_wide(faces: list[list[Face]], crop_share: float) -> bool:
    """A shot a 9:16 crop cannot hold: several people spread wider than the crop window, or no face to hold on."""
    spots: list[list[float]] = []
    for found in faces:
        for face in found:
            if face.w < MIN_FACE_W:
                continue
            spot = next((s for s in spots if abs(s[0] - face.cx) < SAME_FACE), None)
            if spot is None:
                spots.append([face.cx, 1])
            else:
                spot[1] += 1
    steady = [cx for cx, hits in spots if hits >= max(2, len(faces) // 3)]
    if not steady:
        return True
    return len(steady) >= 2 and max(steady) - min(steady) > 0.8 * crop_share


def motion_centre(frames: list[Any]) -> float | None:
    """Where things move in a shot (share of the width): people move, shelves and walls do not."""
    import numpy as np

    if len(frames) < 2:
        return None
    grey = [f.astype(np.float32).mean(axis=2) for f in frames]
    columns = np.sum([np.abs(b - a).sum(axis=0) for a, b in itertools.pairwise(grey)], axis=0)
    if columns.sum() <= 0:
        return None
    return float((columns * np.arange(len(columns))).sum() / columns.sum() / len(columns))


def locked_crop_path(source: str | Path, segments: list[Any], info: dict[str, Any], params: dict[str, Any], fps_out: int = 30) -> CropPath:
    """A fixed camera: one frame per camera shot, on whoever is speaking in it. It never follows a head that
    moves or nods; it changes only where the source cuts to another shot (or at our own edit points)."""
    src_w, src_h = info["width"], info["height"]
    tightness = max(1.0, float(params.get("tightness", 1.0)))
    crop_h = int(src_h / tightness) // 2 * 2
    crop_w = min(src_w, int(round(crop_h * 9 / 16 / 2) * 2))
    crop_h = min(crop_h, int(round(crop_w * 16 / 9 / 2) * 2))
    detector = FaceDetector()
    times, frames, faces, new_segment, heights = [], [], [], [], []
    for seg in segments:
        first = True
        for src_t, frame in sample_frames(source, seg.src_start, seg.src_end, info=info):
            found = detector.detect(frame)
            times.append(seg.out_start + (src_t - seg.src_start))
            frames.append(frame)
            faces.append(found)
            new_segment.append(first)
            heights += [f.cy * src_h for f in found]
            first = False
    starts = find_shots(times, frames, new_segment)
    max_x = max(src_w - crop_w, 0)
    keyframes: list[tuple[float, int]] = []
    wide: list[tuple[float, float]] = []
    found_samples = 0
    clip_end = segments[-1].out_end if segments else 0.0
    for k, start in enumerate(starts):
        end = starts[k + 1] if k + 1 < len(starts) else len(times)
        if params.get("letterbox_wide", True) and shot_is_wide(faces[start:end], crop_w / src_w):
            t0 = 0.0 if k == 0 else (times[start - 1] + times[start]) / 2
            t1 = clip_end if end >= len(times) else (times[end - 1] + times[end]) / 2
            if wide and abs(wide[-1][1] - t0) < 1e-3:
                wide[-1] = (wide[-1][0], t1)
            else:
                wide.append((round(t0, 3), round(t1, 3)))
        cx = speaker_in_shot(faces[start:end], frames[start:end])
        if cx is None:  # no face we trust (a side-on face, a wide shot): frame where people move
            cx = motion_centre(frames[start:end])
        found_samples += sum(1 for f in faces[start:end] if f)
        centre = (cx if cx is not None else 0.5) * src_w
        x = int(round(min(max(centre - crop_w / 2, 0), max_x) / 2) * 2)
        at = 0.0 if k == 0 else (times[start - 1] + times[start]) / 2  # switch halfway between the samples around the cut
        if not keyframes or keyframes[-1][1] != x:
            keyframes.append((round(at, 3), x))
    crop_y = 0
    if crop_h < src_h:
        heights.sort()
        centre_y = heights[len(heights) // 2] if heights else src_h * 0.4
        crop_y = int(min(max(centre_y - crop_h * 0.4, 0), src_h - crop_h)) // 2 * 2
    share = found_samples / len(times) if times else 0.0
    notes = [f"locked camera: {len(starts)} shots" + (f", {len(wide)} wide (letterboxed)" if wide else "")]
    return CropPath(crop_w, crop_h, keyframes or [(0.0, max_x // 2)], share, detector.kind, notes, crop_y=crop_y, wide=wide)


def grab_frame(source: str | Path, at: float, info: dict[str, Any], width: int = SAMPLE_WIDTH):
    """One small RGB frame at a source time (read from the file or link, never saved)."""
    import numpy as np

    height = int(round(info["height"] * width / info["width"] / 2) * 2)
    cmd = [ffmpeg_path(), "-v", "error", "-ss", f"{at:.3f}", *input_args(source), "-i", str(source), "-frames:v", "1",
           "-vf", f"scale={width}:{height}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]  # fmt: skip
    raw = subprocess.run(cmd, capture_output=True, check=False).stdout
    if len(raw) < width * height * 3:
        return None
    return np.frombuffer(raw[: width * height * 3], dtype=np.uint8).reshape(height, width, 3)


def visual_probe(source: str | Path, info: dict[str, Any], samples: int = 10) -> dict[str, Any]:
    """The picture measurements the format rules use, from a few frames spread through the video."""
    import statistics

    detector = FaceDetector()
    counts: list[int] = []
    areas: list[float] = []
    centres: list[float] = []
    corner = 0
    for i in range(samples):
        frame = grab_frame(source, info["duration"] * (i + 0.5) / samples, info)
        if frame is None:
            continue
        faces = detector.detect(frame)
        counts.append(len(faces))
        for face in faces:
            areas.append(face.w * face.h * 100)
            centres.append(face.cx)
            if face.w < 0.12 and (face.cx < 0.3 or face.cx > 0.7) and (face.cy < 0.3 or face.cy > 0.7):
                corner += 1
    seen = len(counts) or 1
    return {
        "aspect_ratio": round(info["width"] / info["height"], 3),
        "avg_faces": round(sum(counts) / seen, 2),
        "max_faces": max(counts, default=0),
        "pct_no_face": round(sum(1 for c in counts if c == 0) / seen, 2),
        "median_face_area_pct": round(statistics.median(areas), 2) if areas else None,
        "corner_face_pct": round(corner / max(len(areas), 1), 2) if areas else 0.0,
        "face_position_std": round(statistics.pstdev(centres), 3) if len(centres) > 1 else 0.0,
        "detector": detector.kind,
        "frames_read": len(counts),
    }


def sendcmd_text(path: CropPath, target: str = "crop@track") -> str:
    """ffmpeg sendcmd commands that move the crop window over time."""
    return "".join(f"{t:.3f} {target} x {x};\n" for t, x in path.keyframes)
