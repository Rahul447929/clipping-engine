"""ASS subtitles for one clip: word-by-word captions, the hook card and annotations.

The file is burned in by ffmpeg's libass filter. Everything is placed on a
1080x1920 canvas using the caption styles in ``shared/caption_styles.yaml``,
the niche's brand colours, and the safe zones in the platform rules.
"""

from __future__ import annotations

import itertools
import math
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from clipper import prompt_library as pl
from clipper.timeline import TimedWord, Timeline

WIDTH, HEIGHT = 1080, 1920
SIDE_MARGIN = 90  # keeps text clear of the right-hand buttons and the left edge
CHUNK_PAUSE_S = 0.35  # a pause this long starts a new caption chunk
CHUNK_TAIL_S = 0.25  # how long a chunk stays after its last word
POP_MS = 120
ANNOTATION_MIN_S, ANNOTATION_MAX_S = 2.5, 4.0
TEXT_GAP = 24  # space between an annotation and the captions below it
FONT_DIR = Path(__file__).resolve().parent / "fonts"

# Stand-ins already on macOS, used until the real (free) fonts are put in clipper/fonts.
FONT_FALLBACKS = {
    "Montserrat ExtraBold": ("Arial Black", False),
    "Montserrat Bold": ("Arial Black", False),
    "Anton": ("Impact", False),
    "Inter ExtraBold": ("Helvetica Neue", True),
    "Inter Bold": ("Helvetica Neue", True),
    "Inter SemiBold": ("Helvetica Neue", True),
    "Lora Bold": ("Georgia", True),
    "Noto Sans Devanagari Bold": ("Kohinoor Devanagari", True),
    "Noto Sans Devanagari SemiBold": ("Kohinoor Devanagari", True),
    "Noto Serif Devanagari Bold": ("Kohinoor Devanagari", True),
}


@dataclass
class Font:
    name: str
    bold: bool
    substituted_for: str | None = None


def resolve_font(name: str, font_dir: Path = FONT_DIR) -> Font:
    """Use the playbook's font when its file is in clipper/fonts, else a macOS stand-in."""
    key = re.sub(r"[^a-z0-9]", "", name.lower())
    if font_dir.is_dir():
        for path in font_dir.iterdir():
            if path.suffix.lower() in (".ttf", ".otf", ".ttc") and re.sub(r"[^a-z0-9]", "", path.stem.lower()).startswith(key[:10]):
                return Font(name, False)
    family, bold = FONT_FALLBACKS.get(name, ("Helvetica Neue", True))
    return Font(family, bold, substituted_for=name)


def ass_color(hex_color: str) -> str:
    """'RRGGBB' or 'RRGGBBAA' (AA = opacity) to ASS '&HAABBGGRR' (AA = transparency)."""
    hex_color = hex_color.strip().lstrip("#")
    r, g, b = hex_color[0:2], hex_color[2:4], hex_color[4:6]
    alpha = 255 - int(hex_color[6:8], 16) if len(hex_color) == 8 else 0
    return f"&H{alpha:02X}{b}{g}{r}".upper()


def ass_text(text: str) -> str:
    """Make text safe inside an ASS event (no override blocks, no line codes)."""
    return text.replace("\\", "/").replace("{", "(").replace("}", ")").replace("\n", " ")


def ass_time(seconds: float) -> str:
    seconds = max(seconds, 0.0)
    cs = round(seconds * 100)
    h, rest = divmod(cs, 360000)
    m, rest = divmod(rest, 6000)
    s, cs = divmod(rest, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def has_devanagari(text: str) -> bool:
    return any("DEVANAGARI" in unicodedata.name(ch, "") for ch in text)


def wrap(words: list[str], max_chars: int, max_lines: int) -> list[list[int]]:
    """Split word indices into lines of at most max_chars, balancing two lines."""
    lines: list[list[int]] = [[]]
    for i, word in enumerate(words):
        current = " ".join(words[j] for j in lines[-1])
        if lines[-1] and len(current) + 1 + len(word) > max_chars and len(lines) < max_lines:
            lines.append([])
        lines[-1].append(i)
    if len(lines) == 2 and len(lines[1]) == 1 and len(lines[0]) > 2:  # avoid a single orphan word on line two
        lines[1].insert(0, lines[0].pop())
    return lines


def chunk_words(words: list[TimedWord], style: dict[str, Any], speaker_lines: set[int] | None = None) -> list[list[TimedWord]]:
    """Group spoken words into caption chunks of the style's size (never mixing two speakers)."""
    low, high = style["words_per_chunk"]
    max_chars = style["max_chars_per_line"] * style["max_lines"]
    speakers = speaker_lines or set()
    chunks: list[list[TimedWord]] = []
    current: list[TimedWord] = []
    for i, word in enumerate(words):
        current.append(word)
        nxt = words[i + 1] if i + 1 < len(words) else None
        text = " ".join(w.text for w in current)
        ends_sentence = word.text[-1:] in ".?!…।"
        soft_break = word.text[-1:] in ",;:"
        pause = nxt is not None and nxt.start - word.end > CHUNK_PAUSE_S
        jump = nxt is not None and nxt.start < word.end - 0.05  # the clip cut back (cold open)
        too_long = nxt is not None and len(text) + 1 + len(nxt.text) > max_chars
        new_speaker = nxt is not None and (word.line in speakers) != (nxt.line in speakers)
        if (
            nxt is None
            or len(current) >= high
            or too_long
            or jump
            or new_speaker
            or ((ends_sentence or pause) and len(current) >= 1)
            or (soft_break and len(current) >= low)
        ):
            chunks.append(current)
            current = []
    return chunks


def _emphasis_indices(words: list[TimedWord], phrases: list[str]) -> set[int]:
    toks = [(pl.tokens(w.text) or [""])[0] for w in words]
    marked: set[int] = set()
    for phrase in phrases:
        needle = pl.tokens(phrase)
        if not needle:
            continue
        for i in range(len(toks) - len(needle) + 1):
            if toks[i : i + len(needle)] == needle:
                marked.update(range(i, i + len(needle)))
    return marked


@dataclass
class CaptionLook:
    style_id: str
    style: dict[str, Any]
    font: Font
    deva_font: Font
    highlight: str
    emphasis: str


def caption_look(lib: pl.Library, style_id: str, brand: dict[str, Any]) -> CaptionLook | None:
    if style_id == pl.NO_CAPTIONS:
        return None
    style = lib.caption_styles[style_id]
    return CaptionLook(
        style_id,
        style,
        resolve_font(style["font"]),
        resolve_font(style["fallback_font"]),
        brand.get("caption_highlight_color", style["highlight_color"]),
        brand.get("emphasis_color", style["emphasis_color"]),
    )


def is_filler(text: str, fillers: set[str]) -> bool:
    toks = pl.tokens(text)
    return bool(toks) and all(tok in fillers for tok in toks)


def caption_events(
    look: CaptionLook,
    words: list[TimedWord],
    emphasis_phrases: list[str],
    seam_y: int | None,
    colour_policy: str = "active",
    speaker_lines: list[int] | None = None,
    fillers: set[str] | None = None,
    lift: tuple[float, int] | None = None,
) -> list[str]:
    """Dialogue lines for the captions.

    ``lift`` = (until, y): captions that start before ``until`` sit with their
    bottom at ``y`` instead (above a hook title that occupies their usual place).

    ``colour_policy``: "keyword" colours only the accent words, "speaker" colours
    the second speaker's lines, "none" uses no colour, "active" (legacy)
    highlights each word as it is spoken. Fillers are never shown.
    """
    style = look.style
    fillers = fillers or set()
    speakers = set(speaker_lines or [])
    spoken = [w for w in words if not w.marker and pl.tokens(w.text) and not is_filler(w.text, fillers)]
    marked = _emphasis_indices(spoken, emphasis_phrases) if colour_policy in ("keyword", "active") else set()
    speaker_colour = ass_color(style.get("speaker_color", look.emphasis))
    box_colour = ass_color(style.get("box_color", look.emphasis))
    position = f"\\an5\\pos({WIDTH // 2},{seam_y})" if seam_y else ""
    events = []
    index = 0
    chunks = chunk_words(spoken, style, speakers)
    for c, chunk in enumerate(chunks):
        texts = [w.text.upper() if style["uppercase"] else w.text for w in chunk]
        layout = wrap(texts, style["max_chars_per_line"], style["max_lines"])
        chunk_end = chunk[-1].end + CHUNK_TAIL_S
        if c + 1 < len(chunks):
            chunk_end = min(chunk_end, chunks[c + 1][0].start)
        font_tag = f"\\fn{look.deva_font.name}" if has_devanagari(" ".join(texts)) else ""
        per_word = style["reveal"] == "word" or style["active_word"] == "box" or colour_policy == "active"
        steps = range(len(chunk)) if per_word else [0]
        for k in steps:
            start = chunk[k].start
            end = (chunk[k + 1].start if k + 1 < len(chunk) else chunk_end) if per_word else chunk_end
            if end - start < 0.02:
                continue
            parts = []
            for line in layout:
                pieces = []
                for j in line:
                    tags = []
                    word = chunk[j]
                    is_marked = (index + j) in marked
                    hidden = style["reveal"] == "word" and j > k
                    active = per_word and j == k
                    if hidden:
                        tags.append("\\alpha&HFF&")  # not spoken yet: invisible, but keeps the layout still
                    else:
                        if colour_policy == "speaker" and word.line in speakers:
                            tags.append(f"\\c{speaker_colour}")
                        elif colour_policy == "keyword" and is_marked:
                            tags.append(f"\\c{ass_color(look.emphasis)}")
                        elif colour_policy == "active" and active and style["active_word"] != "none":
                            tags.append(f"\\c{ass_color(look.emphasis if is_marked else look.highlight)}")
                            if style["active_word"] == "pop":
                                tags.append(f"\\fscx115\\fscy115\\t(0,{POP_MS},\\fscx100\\fscy100)")
                        elif colour_policy == "active" and is_marked:
                            tags.append(f"\\c{ass_color(look.emphasis)}")
                        if active and style["active_word"] == "box":
                            tags.append(f"\\c{ass_color(look.highlight)}\\3c{box_colour}\\bord14")
                        if is_marked and style["emphasis"] in ("scale", "both") and colour_policy in ("keyword", "active"):
                            tags.append("\\fscx112\\fscy112")
                    text = ass_text(texts[j])
                    pieces.append("{" + "".join(tags) + "}" + text + "{\\r}" if tags else text)
                parts.append(" ".join(pieces))
            body = "\\N".join(parts)
            where = f"\\an2\\pos({WIDTH // 2},{lift[1]})" if lift and start < lift[0] and not seam_y else position
            events.append(f"Dialogue: 1,{ass_time(start)},{ass_time(end)},Caption,,0,0,0,,{{{where}{font_tag}}}{body}")
        index += len(chunk)
    return events


def story_events(
    clip: dict[str, Any],
    timeline: Timeline,
    motion: dict[str, Any],
    hook: dict[str, Any],
    hook_end: float,
    top_title_bottom: int,
    notes: list[str],
) -> list[str]:
    """The story layer: each beat in the story band while its line plays, the takeaway over the last seconds.

    Beats wait until a short hook card has gone, never overlap each other and
    end before the takeaway starts. A reveal beat and the takeaway use the
    accent box; the others a dark box.
    """
    story = clip.get("story") or {}
    duration = timeline.duration
    band_y = top_title_bottom + STORY_GAP if top_title_bottom else STORY_Y
    text_motion = motion["text"]
    calm = text_motion in ("fade", "rise", "type")
    events: list[str] = []

    takeaway = story.get("takeaway") or {}
    takeaway_start = duration
    if str(takeaway.get("text", "")).strip():
        takeaway_start = max(hook_end + 0.3, duration - TAKEAWAY_S)
        if duration - takeaway_start < 1.2:
            notes.append("takeaway skipped: the clip is too short to show it after the hook")
            takeaway_start = duration

    planned = []
    hook_whole_clip = clip.get("keep_hook_card") or hook.get("seconds") == "whole"
    for beat in sorted(story.get("beats") or [], key=lambda b: b["line"]):
        span = timeline.main_play(beat["line"])
        if not span:
            notes.append(f"beat on line {beat['line']} has no playing time; skipped")
            continue
        start = span[0] if hook_whole_clip else max(span[0], hook_end)
        read = min(BEAT_MAX_S, max(BEAT_MIN_S + 0.8, 0.32 * len(beat["text"].split()) + 1.2))
        planned.append([start, min(start + read, takeaway_start - 0.1, duration), beat])
    for a, b in itertools.pairwise(planned):
        a[1] = min(a[1], b[0] - 0.05)
    if planned and takeaway_start < duration and planned[-1][1] - planned[-1][0] < BEAT_MIN_S:
        later = min(duration - 1.6, planned[-1][0] + BEAT_MIN_S + 0.3)  # let the last beat land, then the takeaway
        if later - planned[-1][0] >= BEAT_MIN_S + 0.1:
            takeaway_start = later
            planned[-1][1] = later - 0.1
    for start, end, beat in planned:
        if end - start < BEAT_MIN_S:
            notes.append(f"beat '{beat['text']}' had under {BEAT_MIN_S} s on screen; skipped")
            continue
        reveal = beat.get("kind") == "reveal"
        beat_motion = text_motion if calm or (reveal and text_motion == "slam") else ("stamp" if reveal else "pop")
        lines, size = _fitted(beat["text"], 22 if not reveal else 18, 70 if reveal else 62)
        font = size + (f"\\fn{resolve_font('Noto Sans Devanagari Bold').name}" if has_devanagari(beat["text"]) else "")
        events += text_events(4, start, end, "Reveal" if reveal else "Beat", WIDTH // 2, band_y, lines, beat_motion, "\\an8" + font)
    if takeaway_start < duration:
        lines, size = _fitted(takeaway["text"].upper(), 16, 76)
        font = size + (f"\\fn{resolve_font('Noto Sans Devanagari Bold').name}" if has_devanagari(takeaway["text"]) else "")
        events += text_events(
            4, takeaway_start, duration, "Takeaway", WIDTH // 2, band_y, lines, text_motion if calm else "stamp", "\\an8" + font
        )
    return events


def _card_lines(text: str, max_chars: int, max_lines: int = 2) -> list[str]:
    words = text.split()
    return [" ".join(words[j] for j in line) for line in wrap(words, max_chars, max_lines)]


def _fitted(text: str, max_chars: int, size: int) -> tuple[list[str], str]:
    """Story-band text in up to three lines, with a smaller font size when a line is still too long."""
    lines = _card_lines(text, max_chars, 3)
    longest = max((len(line) for line in lines), default=0)
    return lines, (f"\\fs{max(int(size * 0.6), int(size * max_chars / longest))}" if longest > max_chars else "")


HOOK_BOX_Y = 1150  # centre of a box hook card: chest height, under the face
HOOK_BOTTOM = 1490  # a kicker title ends just above the app's bottom bar; captions move above it while it shows
HEADLINE_LINE = 98  # height of one headline line
KICKER_LINE = 62  # height of the kicker line
TOP_TITLE_Y = 270  # top of a title_top card, just under the app's top bar
NAME_TAG = (940, 600)  # right edge and middle of a guest's name tag, beside the head
CALLOUT_Y = 1000  # centre of a number callout, between the face and the captions
STORY_Y = 290  # top of the story band (beats and the takeaway), just under the app's top bar
STORY_GAP = 24  # space between a top title and the story band under it
BEAT_MIN_S, BEAT_MAX_S = 1.4, 4.2  # how long a beat stays on screen
TAKEAWAY_S = 2.8  # the takeaway covers the last seconds of the clip
TYPE_CPS = 30  # letters per second for the typewriter motion
TYPE_MAX_STEPS = 24
FLASH_MS = 120
PROGRESS_PX = 12


def _place(motion: str, x: int, y: int) -> str:
    """Override tags that put a text at (x, y) and bring it on screen with the chosen motion."""
    if motion == "rise":
        return f"\\move({x},{y + 40},{x},{y},0,300)\\fad(300,150)"
    if motion == "settle":  # solid from the first frame, drifts 24 px into place
        return f"\\move({x},{y + 24},{x},{y},0,250)\\fad(0,150)"
    pos = f"\\pos({x},{y})"
    if motion == "pop":
        return pos + "\\fad(0,150)\\fscx85\\fscy85\\t(0,120,\\fscx105\\fscy105)\\t(120,220,\\fscx100\\fscy100)"
    if motion == "stamp":
        return pos + f"\\org({x},{y})\\fad(0,150)\\fscx130\\fscy130\\frz4\\t(0,180,\\fscx100\\fscy100\\frz0)"
    if motion == "slam":
        return pos + "\\fad(0,150)\\fscx160\\fscy160\\alpha&H80&\\t(0,140,\\fscx100\\fscy100\\alpha&H00&)"
    return pos + "\\fad(250,150)"  # fade, and the final frame of type


def _typed(lines: list[str], shown: int) -> str:
    """The first ``shown`` letters visible, the rest invisible but still taking their place."""
    out = []
    for line in lines:
        visible, hidden = line[: max(shown, 0)], line[max(shown, 0) :]
        shown -= len(line)
        text = ass_text(visible)
        if hidden:
            text += "{\\alpha&HFF&}" + ass_text(hidden) + "{\\alpha&H00&}"
        out.append(text)
    return "\\N".join(out)


def text_events(
    layer: int, start: float, end: float, style: str, x: int, y: int, lines: list[str], motion: str, prefix: str = ""
) -> list[str]:
    """Dialogue lines that show ``lines`` at (x, y) from ``start`` to ``end`` with the chosen motion.
    ``prefix`` holds extra override tags such as the alignment or a font switch."""
    if end - start < 0.05 or not lines:
        return []
    head = f"Dialogue: {layer},{{}},{{}},{style},,0,0,0,,"
    body = "\\N".join(ass_text(line) for line in lines)
    if motion != "type":
        return [head.format(ass_time(start), ass_time(end)) + "{" + prefix + _place(motion, x, y) + "}" + body]
    total = sum(len(line) for line in lines)
    step = max(1, math.ceil(total / TYPE_MAX_STEPS))
    events, shown, t = [], step, start
    while shown < total and t < end:
        nxt = min(end, t + step / TYPE_CPS)
        events.append(head.format(ass_time(t), ass_time(nxt)) + "{" + prefix + f"\\pos({x},{y})" + "}" + _typed(lines, shown))
        shown, t = shown + step, nxt
    if t < end:
        events.append(head.format(ass_time(t), ass_time(end)) + "{" + prefix + f"\\pos({x},{y})\\fad(0,150)" + "}" + body)
    return events


def flash_event(at: float, duration: float, alpha: str = "60") -> str:
    """A full-frame white flash that fades out in FLASH_MS. ``alpha`` is its starting transparency (00 = solid)."""
    end = min(duration, at + FLASH_MS / 1000 + 0.02)
    shape = f"m 0 0 l {WIDTH} 0 {WIDTH} {HEIGHT} 0 {HEIGHT}"
    return (
        f"Dialogue: 0,{ass_time(at)},{ass_time(end)},Shape,,0,0,0,,"
        f"{{\\an7\\pos(0,0)\\p1\\1c&HFFFFFF&\\alpha&H{alpha}&\\t(0,{FLASH_MS},\\alpha&HFF&)}}{shape}{{\\p0}}"
    )


def progress_event(duration: float, colour: str) -> str:
    """A thin bar along the top edge that fills as the clip plays."""
    shape = f"m 0 0 l {WIDTH} 0 {WIDTH} {PROGRESS_PX} 0 {PROGRESS_PX}"
    ms = round(duration * 1000)
    return (
        f"Dialogue: 0,{ass_time(0)},{ass_time(duration)},Shape,,0,0,0,,"
        f"{{\\an7\\pos(0,0)\\p1\\1c{colour}\\fscx0\\t(0,{ms},\\fscx100)}}{shape}{{\\p0}}"
    )


def _style_line(name: str, font: Font, size: int, primary: str, outline: str, back: str, border_style: int,
                outline_px: int, shadow_px: int, alignment: int, margin_v: int, italic: bool = False) -> str:  # fmt: skip
    return (
        f"Style: {name},{font.name},{size},{primary},&H000000FF,{outline},{back},{-1 if font.bold else 0},{-1 if italic else 0},"
        f"0,0,100,100,0,0,{border_style},{outline_px},{shadow_px},{alignment},{SIDE_MARGIN},{SIDE_MARGIN},{margin_v},1"
    )


HOOK_STYLES = ("Hook", "Kicker", "Headline", "TopTitle")
OVERLAY_STYLES = (*HOOK_STYLES, "Note", "Callout", "Beat", "Reveal", "Takeaway")
MIN_TEXT_S = 0.6  # a caption or note left with less time than this is dropped rather than flashed


def _parse_time(text: str) -> float:
    h, m, s = text.split(":")
    return int(h) * 3600 + int(m) * 60 + float(s)


def one_text_at_a_time(events: list[str]) -> list[str]:
    """House style (DECISIONS.md, the owner's saved Reels): one text element on screen at a time.

    The hook card owns the screen while it shows: notes and story beats that would start under it wait
    until it is gone. Captions step aside whenever any other text is up. Shapes (flashes, the progress
    bar) are not text and stay as they are.
    """
    parsed = []
    for event in events:
        head, sep, rest = event.partition(",,0,0,0,,")
        parts = head.split(",")
        if not sep or len(parts) != 4 or not parts[0].startswith("Dialogue:"):
            parsed.append((None, event))
            continue
        parsed.append(([parts[0], _parse_time(parts[1]), _parse_time(parts[2]), parts[3]], rest))
    hook = [(f[1], f[2]) for f, _ in parsed if f and f[3] in HOOK_STYLES]
    hook_end = max((b for _, b in hook), default=0.0)
    clip_end = max((f[2] for f, _ in parsed if f), default=0.0)
    label = bool(hook) and hook_end >= 0.9 * clip_end  # a title kept for the whole clip is a label: captions still show
    if label:
        hook = []
    out_fields = []
    for fields, rest in parsed:
        if fields and fields[3] in OVERLAY_STYLES and fields[3] not in HOOK_STYLES and fields[1] < hook_end:
            fields = [fields[0], hook_end, fields[2], fields[3]]
            if fields[2] - fields[1] < MIN_TEXT_S:
                continue
        out_fields.append((fields, rest))
    overlays = sorted((f[1], f[2]) for f, _ in out_fields if f and f[3] in OVERLAY_STYLES and not (label and f[3] in HOOK_STYLES))
    kept: list[str] = []
    for fields, rest in out_fields:
        if not fields:
            kept.append(rest)
            continue
        layer, start, end, style = fields
        if style == "Caption":
            for a, b in overlays:
                if b <= start or a >= end:
                    continue
                if a <= start:  # an overlay covers the caption's start: begin after it
                    start = b
                else:  # an overlay starts during the caption: end before it
                    end = min(end, a)
                if end - start < MIN_TEXT_S:
                    break
            if end - start < MIN_TEXT_S:
                continue
        kept.append(f"{layer},{ass_time(start)},{ass_time(end)},{style},,0,0,0,,{rest}")
    return kept


def build_ass(
    lib: pl.Library,
    clip: dict[str, Any],
    timeline: Timeline,
    defaults: dict[str, Any],
    caption_style: str,
    seam_y: int | None = None,
    caption_margin_v: int | None = None,
) -> tuple[str, list[str]]:
    """The full .ass file for a clip, and notes (font stand-ins and the like).

    The edit style in ``defaults`` decides the hook card (kicker title, centred
    box or top title), the colour policy and how each annotation kind looks.
    """
    brand = defaults.get("brand") or {}
    cards = lib.text_cards
    hook_cfg, note_cfg = cards["hook_card"], cards["context_card"]
    hook = defaults.get("hook") or {"type": "box_center", "seconds": hook_cfg["show_until_s"]}
    colour_policy = defaults.get("colour_policy", "active")
    fillers = {w.casefold() for w in lib.taxonomy.get("fillers", [])}
    notes: list[str] = []
    look = caption_look(lib, caption_style, brand)
    accent = brand.get("emphasis_color") or (look.style["emphasis_color"] if look else "FFD60A")
    hook_font = resolve_font(hook_cfg["font"])
    note_font = resolve_font(note_cfg["font"])
    native_font = resolve_font("Inter Bold")
    headline_font = look.font if look else hook_font
    for font in [hook_font, note_font] + ([look.font] if look else []):
        if font.substituted_for and f"font {font.substituted_for} → {font.name}" not in notes:
            notes.append(f"font {font.substituted_for} → {font.name}")

    brand_card = brand.get("hook_card") or {}
    box_text = hook.get("text_color") or brand_card.get("text_color") or hook_cfg["text_color"]
    box_fill = hook.get("box_color") or brand_card.get("box_color") or hook_cfg["box_color"]
    black = ass_color("000000")
    styles = [
        _style_line(
            "Hook", hook_font, hook_cfg["size_px"], ass_color(box_text), ass_color(box_fill), black, 3, hook_cfg["box_padding_px"], 0, 5, 0
        ),
        _style_line("Kicker", hook_font, 54, ass_color("FFFFFF"), black, ass_color("00000099"), 1, 4, 2, 2, 0),
        _style_line("Headline", headline_font, 92, ass_color(accent), black, ass_color("00000099"), 1, 7, 3, 8, 0),
        _style_line("TopTitle", native_font, 72, ass_color("FFFFFF"), black, ass_color("00000099"), 1, 5, 2, 8, 0),
        _style_line(
            "Note",
            note_font,
            note_cfg["size_px"],
            ass_color(note_cfg["text_color"]),
            ass_color(note_cfg["box_color"]),
            black,
            3,
            note_cfg["box_padding_px"],
            0,
            2,
            0,
        ),
        _style_line("Callout", headline_font, 88, ass_color(accent), black, ass_color("00000099"), 1, 6, 3, 5, 0),
        _style_line("Beat", note_font, 62, ass_color("FFFFFF"), ass_color("000000D9"), black, 3, 20, 0, 8, 0),
        _style_line("Reveal", headline_font, 70, ass_color("000000"), ass_color(accent), black, 3, 20, 0, 8, 0),
        _style_line("Takeaway", headline_font, 76, ass_color("000000"), ass_color(accent), black, 3, 22, 0, 8, 0),
        _style_line("Shape", note_font, 20, ass_color("FFFFFF"), black, black, 1, 0, 0, 7, 0),
    ]
    if look:
        st = look.style
        styles.append(
            _style_line(
                "Caption",
                look.font,
                st["size_px"],
                ass_color(st["text_color"]),
                ass_color(st["outline_color"]),
                ass_color(st["shadow_color"] + "99"),
                1,
                st["outline_px"],
                st["shadow_px"],
                2,
                caption_margin_v or st["margin_v_px"],
                italic=bool(st.get("italic")),
            )
        )

    events: list[str] = []
    duration = timeline.duration
    transform = defaults.get("transform") or {}
    motion = {
        "text": transform.get("text", "fade"),
        "camera": transform.get("camera", "static"),
        "impact": list(transform.get("impact", [])),
        "impact_lines": [],
        "progress_bar": False,
        **(clip.get("motion") or {}),
    }
    text_motion = motion["text"]
    hook_motion = text_motion if text_motion in ("pop", "stamp", "slam") else "settle"  # frame one must show the hook
    text = clip["hook_card"].strip()
    deva = f"{{\\fn{resolve_font('Noto Sans Devanagari Bold').name}}}" if has_devanagari(text) else ""
    seconds = duration if hook.get("seconds") == "whole" else float(hook.get("seconds", hook_cfg["show_until_s"]))
    hook_end = duration if clip.get("keep_hook_card") else min(duration, seconds)
    top_title_bottom = 0
    hook_band: tuple[int, int] | None = None  # (top, bottom) of a hook that sits in the captions' zone
    if hook["type"] == "kicker_title":
        kicker, _, headline = text.partition("|") if "|" in text else ("", "", text)
        head_lines = _card_lines(headline.strip().upper(), 16)
        headline_top = HOOK_BOTTOM - len(head_lines) * HEADLINE_LINE
        top = headline_top
        if kicker.strip():
            top = headline_top - KICKER_LINE
            events += text_events(3, 0, hook_end, "Kicker", WIDTH // 2, headline_top - 4, [kicker.strip().upper()], "settle", deva)
        events += text_events(3, 0, hook_end, "Headline", WIDTH // 2, headline_top, head_lines, hook_motion, deva)
        hook_band = (top, HOOK_BOTTOM)
    elif hook["type"] == "title_top":
        lines = _card_lines(text.replace("|", " "), 22)
        top_title_bottom = TOP_TITLE_Y + len(lines) * 88
        events += text_events(3, 0, hook_end, "TopTitle", WIDTH // 2, TOP_TITLE_Y, lines, hook_motion, deva)
    else:
        box_lines = _card_lines(text.replace("|", " "), 20)
        events += text_events(3, 0, hook_end, "Hook", WIDTH // 2, HOOK_BOX_Y, box_lines, hook_motion, deva)
        half = (len(box_lines) * int(hook_cfg["size_px"] * 1.25) + 2 * hook_cfg["box_padding_px"]) // 2
        hook_band = (HOOK_BOX_Y - half, HOOK_BOX_Y + half)

    # Lower third position: above the caption block (or where captions would be).
    if look:
        caption_margin = caption_margin_v or look.style["margin_v_px"]
        caption_block = look.style["max_lines"] * look.style["size_px"] * 1.2
    else:
        caption_margin, caption_block = lib.caption_styles["clean_sentence"]["margin_v_px"], 0
    note_bottom = int(HEIGHT - caption_margin - caption_block - 2 * note_cfg["box_padding_px"] - TEXT_GAP)
    if seam_y:
        note_bottom = int(seam_y - caption_block / 2 - 2 * note_cfg["box_padding_px"] - TEXT_GAP)

    # Annotations: while their line plays, one at a time. A name tag beside the speaker,
    # a number as a big callout, steps under a top title, everything else as a lower third.
    planned = []
    for note in clip.get("annotations") or []:
        span = timeline.main_play(note["line"])
        if not span:
            notes.append(f"annotation on line {note['line']} has no playing time; skipped")
            continue
        start = span[0]
        end = min(duration, max(start + ANNOTATION_MIN_S, min(span[1] + 0.5, start + ANNOTATION_MAX_S)))
        planned.append([start, end, note["text"], note.get("kind", "context")])
    planned.sort()
    for a, b in itertools.pairwise(planned):
        a[1] = min(a[1], b[0])
    for start, end, note_text, kind in planned:
        if end - start < 0.8:
            notes.append(f"annotation '{note_text}' had under 1 s on screen; skipped")
            continue
        when = f"Dialogue: 2,{ass_time(start)},{ass_time(end)}"
        if kind == "who":
            body = "\\N".join(ass_text(line) for line in _card_lines(note_text, 22))
            events.append(f"{when},Note,,0,0,0,,{{\\an6\\pos({NAME_TAG[0]},{NAME_TAG[1]})}}{body}")
        elif kind == "number":
            body = "\\N".join(ass_text(line) for line in _card_lines(note_text, 18))
            events.append(f"{when},Callout,,0,0,0,,{{\\pos({WIDTH // 2},{CALLOUT_Y})}}{body}")
        elif kind == "step" and top_title_bottom:
            events.append(f"{when},TopTitle,,0,0,0,,{{\\pos({WIDTH // 2},{top_title_bottom + 24})}}{ass_text(note_text)}")
        else:
            body = "\\N".join(ass_text(line) for line in _card_lines(note_text, 30))
            events.append(f"{when},Note,,0,0,0,,{{\\an2\\pos({WIDTH // 2},{note_bottom})}}{body}")

    events += story_events(clip, timeline, motion, hook, hook_end, top_title_bottom, notes)
    if "flash" in motion["impact"]:
        for n in motion["impact_lines"]:
            span = timeline.main_play(n)
            if span:
                events.append(flash_event(span[0], duration))
    if text_motion == "slam":
        events.append(flash_event(0.14, duration, "80"))  # as the hook lands, light enough to keep frame one readable
    if motion.get("progress_bar"):
        events.append(progress_event(duration, ass_color(accent)))

    if look:
        lift = None
        if hook_band:
            baseline = HEIGHT - (caption_margin_v or look.style["margin_v_px"])
            caption_top = baseline - look.style["max_lines"] * look.style["size_px"] * 1.15
            if caption_top < hook_band[1] and baseline > hook_band[0]:  # the hook sits where the captions usually are
                lift = (hook_end, hook_band[0] - TEXT_GAP)
        events += caption_events(
            look, timeline.words, clip.get("emphasis_words") or [], seam_y, colour_policy, clip.get("speaker_lines") or [], fillers, lift
        )

    events = one_text_at_a_time(events)
    header = "\n".join(
        [
            "[Script Info]",
            "; Generated by clipper/captions.py",
            "ScriptType: v4.00+",
            f"PlayResX: {WIDTH}",
            f"PlayResY: {HEIGHT}",
            "WrapStyle: 2",
            "ScaledBorderAndShadow: yes",
            "YCbCr Matrix: TV.709",
            "",
            "[V4+ Styles]",
            (
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
                "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, "
                "MarginV, Encoding"
            ),
            *styles,
            "",
            "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        ]
    )
    return header + "\n" + "\n".join(events) + "\n", notes
