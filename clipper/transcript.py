"""Transcripts from caption files (SRT or WebVTT), read from a link or a file.

Caption cues give sentence-level timing; words inside a cue are spread evenly.
That is good enough to choose moments and to time captions roughly. Whisper's
word timings will replace it in the pipeline.
"""

from __future__ import annotations

import html
import re
import urllib.request
from pathlib import Path
from typing import Any

MAX_CAPTION_BYTES = 5_000_000
_TIME = r"(\d{1,2}:)?\d{1,2}:\d{2}[,.]\d{1,3}"
_CUE = re.compile(rf"(?P<start>{_TIME})\s*-->\s*(?P<end>{_TIME})[^\n]*\n(?P<text>.*?)(?:\n\s*\n|\Z)", re.DOTALL)


def _seconds(stamp: str) -> float:
    parts = stamp.replace(",", ".").split(":")
    parts = ["0"] * (3 - len(parts)) + parts
    hours, minutes, seconds = parts
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def _clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)  # <i>, <c.colour>, <00:00:01.000>
    text = re.sub(r"\{\\[^}]*\}", "", text)  # {\an8}
    text = html.unescape(text).replace("\u200b", "")
    return " ".join(text.split())


def parse_captions(text: str) -> list[dict[str, Any]]:
    """Segments ``{"start", "end", "text"}`` from SRT or WebVTT text."""
    text = text.lstrip("﻿").replace("\r\n", "\n").replace("\r", "\n") + "\n\n"
    segments = []
    for match in _CUE.finditer(text):
        body = _clean(match.group("text"))
        start, end = _seconds(match.group("start")), _seconds(match.group("end"))
        if body and end > start:
            if segments and body == segments[-1]["text"] and start - segments[-1]["end"] < 0.5:
                segments[-1]["end"] = end  # rolling captions repeat a line
                continue
            segments.append({"start": start, "end": end, "text": body})
    return segments


def read_text(location: str | Path) -> str:
    """Read a caption file from a link or a path, in memory only."""
    location = str(location)
    if location.startswith(("http://", "https://")):
        request = urllib.request.Request(location, headers={"User-Agent": "clipping-engine/0.1"})
        with urllib.request.urlopen(request, timeout=30) as response:
            data = response.read(MAX_CAPTION_BYTES + 1)
        if len(data) > MAX_CAPTION_BYTES:
            raise ValueError("caption file is larger than 5 MB")
        return data.decode("utf-8", errors="replace")
    return Path(location).read_text(encoding="utf-8")
