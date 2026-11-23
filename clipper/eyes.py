"""Eyes' sight: lets Claude see the video, not only read its transcript.

Ollama and Claude choose moments from the timed transcript. Some payoffs are
in the picture, not the words: a face reacting, a crowd, a move, a reveal.
So before Claude judges, each candidate gets one contact sheet: a few frames
from its start to its end, tiled into one image with their times printed on
them (about 700 image tokens per candidate). Before Claude edits, each kept
clip gets a few full frames, so the layout, the text placement and the cover
are chosen by looking.

Frames come only from the approved source, read from its link by ffmpeg like
everything else; only these small JPEGs are written, into the run folder.
The settings are in models.yaml under `eyes`.
"""

from __future__ import annotations

import base64
from pathlib import Path
from typing import Any

from clipper import reframe

TILE_LONG = 480  # long side of one tile in a contact sheet; a 2x2 sheet is then 960 px wide or tall


def window_seconds(lines: list[dict[str, Any]], start_line: int, end_line: int) -> tuple[float, float]:
    by_n = {line["n"]: line for line in lines}
    return float(by_n[start_line]["start"]), float(by_n[end_line]["end"])


def sample_times(start: float, end: float, count: int) -> list[float]:
    """Evenly spread inside the window, never on its very first or last frame."""
    span = max(end - start, 0.1)
    return [round(start + span * (i + 0.5) / count, 2) for i in range(count)]


def _label(image, text: str):
    import cv2

    cv2.rectangle(image, (0, 0), (len(text) * 11 + 10, 24), (0, 0, 0), -1)
    cv2.putText(image, text, (5, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    return image


def contact_sheet(source: str | Path, info: dict[str, Any], start: float, end: float, path: Path, count: int = 4) -> Path | None:
    """Tile `count` frames from start to end into one JPEG (2 columns), each labelled with its time."""
    import cv2
    import numpy as np

    landscape = info["width"] >= info["height"]
    width = TILE_LONG if landscape else int(TILE_LONG * info["width"] / info["height"])
    tiles = []
    for at in sample_times(start, end, count):
        frame = reframe.grab_frame(source, at, info, width=width - width % 2)
        if frame is None:
            continue
        tiles.append(_label(cv2.cvtColor(np.ascontiguousarray(frame), cv2.COLOR_RGB2BGR), f"{at:.1f}s"))
    if not tiles:
        return None
    while len(tiles) % 2:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i : i + 2]) for i in range(0, len(tiles), 2)]
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 80])
    return path


def candidate_sheets(
    source: str | Path, info: dict[str, Any], lines: list[dict[str, Any]], candidates: list[dict[str, Any]], out_dir: Path, count: int = 4
) -> dict[str, Path]:
    """One contact sheet per candidate, from its suggested start line to its end line."""
    sheets: dict[str, Path] = {}
    for cand in candidates:
        start, end = window_seconds(lines, cand["start_line"], cand["end_line"])
        path = contact_sheet(source, info, start, end, out_dir / f"{cand['id']}.jpg", count)
        if path:
            sheets[cand["id"]] = path
    return sheets


def clip_frames(source: str | Path, info: dict[str, Any], start: float, end: float, out_dir: Path, name: str, count: int = 3) -> list[Path]:
    """A few full frames across a kept clip, about 960 px on the long side, for the editor."""
    import cv2
    import numpy as np

    landscape = info["width"] >= info["height"]
    width = 960 if landscape else int(960 * info["width"] / info["height"])
    out: list[Path] = []
    out_dir.mkdir(parents=True, exist_ok=True)
    for i, at in enumerate(sample_times(start, end, count), 1):
        frame = reframe.grab_frame(source, at, info, width=width - width % 2)
        if frame is None:
            continue
        path = out_dir / f"{name}_{i}.jpg"
        image = _label(cv2.cvtColor(np.ascontiguousarray(frame), cv2.COLOR_RGB2BGR), f"{at:.1f}s")
        cv2.imwrite(str(path), image, [cv2.IMWRITE_JPEG_QUALITY, 80])
        out.append(path)
    return out


def image_blocks(items: list[tuple[str, Path]]) -> list[dict[str, Any]]:
    """Claude message content: a short label, then the image, for each item."""
    blocks: list[dict[str, Any]] = []
    for label, path in items:
        data = base64.b64encode(Path(path).read_bytes()).decode("ascii")
        blocks.append({"type": "text", "text": label})
        blocks.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": data}})
    return blocks
