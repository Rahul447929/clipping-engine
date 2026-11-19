"""Edit timeline: turns a checked clip into the exact pieces of source video to keep.

A clip from ``prompt_library.check_final_pick`` says where it starts and ends,
which lines to drop and whether to open on a teaser. This module adds the
mechanical edits (silence trimming, the tail after the last word, the laugh
hold) and returns an ordered list of source segments plus the words that
play in each, already moved onto the output clock.

Pure Python: no ffmpeg, no files. That keeps every timing decision testable.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field
from typing import Any

from clipper import prompt_library as pl

LEAD_IN_S = 0.06  # start a hair before the first word so its first sound is not clipped
MIN_SEGMENT_S = 0.3  # never leave a piece shorter than this between two cuts
COLD_OPEN_TAIL_S = 0.25  # let the teaser line breathe before the cut back


@dataclass
class Segment:
    src_start: float
    src_end: float
    out_start: float
    kind: str  # "cold_open" or "main"

    @property
    def duration(self) -> float:
        return self.src_end - self.src_start

    @property
    def out_end(self) -> float:
        return self.out_start + self.duration


@dataclass
class TimedWord:
    text: str
    start: float  # output clock
    end: float
    line: int
    marker: bool


@dataclass
class Timeline:
    segments: list[Segment]
    words: list[TimedWord]
    line_spans: dict[int, list[tuple[float, float]]] = field(default_factory=dict)  # line -> [(out_start, out_end)]
    notes: list[str] = field(default_factory=list)

    @property
    def duration(self) -> float:
        return self.segments[-1].out_end if self.segments else 0.0

    def to_output(self, src_t: float, prefer: str = "main") -> float | None:
        """Where a source moment plays in the clip (``None`` if it was cut)."""
        hits = [s for s in self.segments if s.src_start - 1e-6 <= src_t <= s.src_end + 1e-6]
        if not hits:
            return None
        seg = next((s for s in hits if s.kind == prefer), hits[0])
        return seg.out_start + (src_t - seg.src_start)

    def first_play(self, line: int) -> float | None:
        """When a line first plays in the clip."""
        spans = self.line_spans.get(line)
        return min(start for start, _ in spans) if spans else None

    def main_play(self, line: int) -> tuple[float, float] | None:
        """Where a line plays in the main body of the clip (after any cold open)."""
        spans = self.line_spans.get(line)
        if not spans:
            return None
        cold_end = next((s.out_end for s in self.segments if s.kind == "cold_open"), 0.0)
        later = [span for span in spans if span[0] >= cold_end - 1e-6]
        return (later or spans)[0]

    def as_dict(self) -> dict[str, Any]:
        return {
            "duration_s": round(self.duration, 3),
            "segments": [
                {"kind": s.kind, "src_start": round(s.src_start, 3), "src_end": round(s.src_end, 3), "out_start": round(s.out_start, 3)}
                for s in self.segments
            ],
            "notes": self.notes,
        }


def _subtract(ranges: list[tuple[float, float]], cut: tuple[float, float]) -> list[tuple[float, float]]:
    out = []
    for start, end in ranges:
        if cut[1] <= start or cut[0] >= end:
            out.append((start, end))
            continue
        if cut[0] > start:
            out.append((start, cut[0]))
        if cut[1] < end:
            out.append((cut[1], end))
    return out


def _words(lines: list[dict[str, Any]], first: int, last: int) -> list[tuple[str, float, float, int]]:
    """(text, start, end, line) for every word of lines first..last, on the source clock."""
    out = []
    for line in lines:
        if first <= line["n"] <= last:
            for word in line.get("words") or []:
                out.append((str(word["word"]), float(word["start"]), float(word["end"]), line["n"]))
            if not line.get("words"):  # no word times: spread the line evenly
                parts = line["text"].split()
                step = (line["end"] - line["start"]) / max(len(parts), 1)
                out += [(p, line["start"] + i * step, line["start"] + (i + 1) * step, line["n"]) for i, p in enumerate(parts)]
    return sorted(out, key=lambda w: w[1])


def build_timeline(
    lib: pl.Library,
    clip: dict[str, Any],
    lines: list[dict[str, Any]],
    defaults: dict[str, Any],
    source_duration: float | None = None,
) -> Timeline:
    """Ordered source segments for one clip, and its words on the output clock."""
    effects = lib.effects
    notes: list[str] = []
    end_limit = source_duration if source_duration else float("inf")

    # 1. The body: start to end, minus dropped lines.
    start = max(0.0, clip["start_s"] - LEAD_IN_S)
    end = clip["end_s"]
    ranges = [(start, end)]
    for cut in clip.get("drop_ranges_s") or []:
        ranges = _subtract(ranges, (cut[0], cut[1]))

    # 2. The tail: hold the reaction, or a short natural pause.
    following = [w for w in _words(lines, clip["end_line"], clip["end_line"] + 2) if w[1] >= end - 0.05]
    if clip.get("ending") == "reaction_hold":
        hold = effects["reaction_hold"]["params"]
        tail_end = end + hold["min_s"]
        for text, _w_start, w_end, _n in following:
            if pl._is_marker(text) and w_end <= end + hold["max_s"]:
                tail_end = max(tail_end, w_end)
            elif not pl._is_marker(text):
                break
        tail_end = min(tail_end, end + hold["max_s"])
    else:
        tail_end = end + effects["tail_pad"]["params"]["default_s"]
        next_spoken = next((w for w in following if not pl._is_marker(w[0]) and w[1] > end + 0.01), None)
        if next_spoken:  # never let the next sentence leak into the tail
            tail_end = min(tail_end, next_spoken[1] - 0.04)
    tail_end = min(tail_end, end_limit)
    if ranges and tail_end > ranges[-1][1]:
        ranges[-1] = (ranges[-1][0], tail_end)

    # 3. Silence trimming inside the body (words and audio markers both count as sound).
    trim = defaults["silence_trim"]
    if trim["enabled"]:
        threshold, keep = trim["threshold_ms"] / 1000, trim["keep_ms"] / 1000
        body_words = [w for w in _words(lines, clip["start_line"], clip["end_line"]) if w[1] >= start - 0.01 and w[2] <= end + 0.01]
        trimmed = 0.0
        for (_a, _s1, a_end, _n1), (_b, b_start, _e2, _n2) in itertools.pairwise(body_words):
            gap = b_start - a_end
            if gap > threshold:
                cut = (a_end + keep / 2, b_start - keep / 2)
                trial = _subtract(ranges, cut)
                if all(e - s >= MIN_SEGMENT_S for s, e in trial):
                    ranges = trial
                    trimmed += cut[1] - cut[0]
        if trimmed:
            notes.append(f"trimmed {trimmed:.1f} s of pauses")

    # 3b. Spoken fillers ("um", "uh") are cut out, but only where the word timings are real.
    if defaults.get("remove_fillers"):
        fillers = {w.casefold() for w in lib.taxonomy.get("fillers", [])}
        timed = {line["n"] for line in lines if line.get("words") and not any(w.get("est") for w in line["words"])}
        removed = 0
        for text, w_start, w_end, n in _words(lines, clip["start_line"], clip["end_line"]):
            toks = pl.tokens(text)
            if n in timed and toks and all(tok in fillers for tok in toks) and start < w_start and w_end < end:
                trial = _subtract(ranges, (w_start - 0.02, w_end + 0.02))
                if all(e - s >= MIN_SEGMENT_S for s, e in trial):
                    ranges = trial
                    removed += 1
        if removed:
            notes.append(f"cut {removed} filler word{'s' if removed > 1 else ''}")

    # 4. Order the segments: cold open first, then the body.
    planned: list[tuple[float, float, str]] = []
    cold = clip.get("cold_open_s")
    if cold:
        planned.append((max(0.0, cold[0] - LEAD_IN_S), min(cold[1] + COLD_OPEN_TAIL_S, end_limit), "cold_open"))
    for s, e in ranges:
        planned.append((s, e, "main"))

    segments: list[Segment] = []
    clock = 0.0
    for s, e, kind in planned:
        if e - s <= 0.01:
            continue
        segments.append(Segment(s, e, clock, kind))
        clock += e - s

    # 5. Words on the output clock (a cold-open line is heard twice, so its words appear twice).
    all_words = _words(lines, clip["start_line"], clip["end_line"] + 2)
    timed: list[TimedWord] = []
    line_spans: dict[int, list[tuple[float, float]]] = {}
    for seg in segments:
        for text, w_start, w_end, n in all_words:
            mid = (w_start + w_end) / 2
            if seg.src_start - 1e-6 <= mid <= seg.src_end + 1e-6:
                o_start = seg.out_start + max(w_start, seg.src_start) - seg.src_start
                o_end = seg.out_start + min(w_end, seg.src_end) - seg.src_start
                timed.append(TimedWord(text, o_start, o_end, n, pl._is_marker(text)))
                span = line_spans.setdefault(n, [])
                if span and abs(span[-1][1] - o_start) < 0.8 and span[-1][0] >= seg.out_start - 1e-6:
                    span[-1] = (span[-1][0], o_end)
                else:
                    span.append((o_start, o_end))
    timed.sort(key=lambda w: w.start)
    return Timeline(segments, timed, line_spans, notes)
