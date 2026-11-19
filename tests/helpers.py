"""Test helpers: turn the plain-text fixtures into Whisper-like segments."""

from __future__ import annotations

from pathlib import Path

FIXTURES = Path(__file__).parent / "fixtures"

MARKER_SECONDS = {"[laughter]": 2.2, "[applause]": 3.0, "[loud]": 1.0, "[music]": 4.0, "[pause]": 1.0}


def segments_from_text(name: str, start_at: float = 0.0) -> list[dict]:
    """One segment per sentence, with word timestamps at a natural speaking rate.

    Blank lines mean a change of speaker (a longer gap). Lines starting with '#'
    are comments. Audio markers such as [laughter] take a few seconds each.
    """
    segments, clock = [], start_at
    for raw in (FIXTURES / name).read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("#"):
            continue
        if not line:
            clock += 0.6
            continue
        words, begin = [], clock
        for token in line.split():
            length = MARKER_SECONDS.get(token, 0.16 + 0.035 * len(token))
            words.append({"word": token, "start": round(clock, 3), "end": round(clock + length, 3)})
            clock += length + 0.04
        segments.append({"start": round(begin, 3), "end": round(clock, 3), "text": line, "words": words})
        clock += 0.3
    return segments
