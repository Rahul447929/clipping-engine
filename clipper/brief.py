"""Clip brief: which prompts a video gets, and why.

Give it a niche and a video's details; it routes the video through the
library and prints a readable brief: format and genre (with the clues that
decided them), how the clips will be cut and packaged, and which prompts the
pipeline will run.

    uv run python -m clipper.brief --niche business_podcasts --title "..." --description "..."
    uv run python -m clipper.brief --niche standup_comedy --title "..." --transcript talk.txt
    uv run python -m clipper.brief --list-niches

It makes no AI calls and never downloads anything. Format and genre come from
the scoring rules; in the real pipeline the local model settles the genre, so
a brief's genre is a preview. Use --format / --genre to force a choice.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from typing import Any

from clipper import prompt_library as pl

SPEECH_SAMPLE_WORDS = 400


def parse_duration(value: Any) -> int | None:
    """Seconds from '5400', '1:30:00' or '90:00'."""
    if value in (None, ""):
        return None
    text = str(value).strip()
    if re.fullmatch(r"\d+(\.\d+)?", text):
        return int(float(text))
    if re.fullmatch(r"\d+(:\d{1,2}){1,2}", text):
        total = 0
        for part in text.split(":"):
            total = total * 60 + int(part)
        return total
    raise ValueError(f"cannot read duration '{value}'; use seconds or h:mm:ss")


def _lines_from_text(lib: pl.Library, text: str, duration: int | None) -> list[dict[str, Any]]:
    """Numbered lines from a plain-text transcript, with times spread evenly."""
    words = text.split()
    if not words:
        return []
    seconds = float(duration or max(len(words) / 2.5, 1))
    return pl.lines_from_segments(lib, [{"start": 0.0, "end": seconds, "text": " ".join(words)}])


def make_brief(
    lib: pl.Library,
    video: dict[str, Any],
    niche_id: str | None = None,
    transcript: str = "",
    probe: dict[str, Any] | None = None,
    force_format: str | None = None,
    force_genre: str | None = None,
    vertical: bool = False,
) -> dict[str, Any]:
    """Route one video through the library. Returns a dict; see brief_markdown()."""
    if niche_id:
        pl._need(lib.niches, niche_id, "niche")
    for kind, value, items in (("format", force_format, lib.formats), ("genre", force_genre, lib.genres)):
        if value:
            pl._need(items, value, kind)
    sample = " ".join(transcript.split()[:SPEECH_SAMPLE_WORDS])
    fallbacks = lib.taxonomy["fallbacks"]
    notes: list[str] = []

    # Format: rules first; when undecided the pipeline asks the local model among the leaders.
    rules = pl.classify_format_by_rules(lib, video, probe, sample, niche_id)
    format_scores = rules["scores"]
    if force_format:
        format_id, format_how = force_format, "chosen by you"
    elif rules["decided"]:
        format_id, format_how = rules["format"], "decided by the rules: " + rules["reason"]
    elif format_scores:
        format_id = format_scores[0]["format"]
        format_how = "tentative: the rules found no clear winner, so in the pipeline the local model chooses among " + ", ".join(
            rules["ask_among"]
        )
    elif niche_id and lib.niches[niche_id].get("usual_formats"):
        format_id = lib.niches[niche_id]["usual_formats"][0]
        format_how = "tentative: no clues found, so this is the niche's most usual format"
    else:
        format_id, format_how = fallbacks["format"], "no clues found, so the generic format"

    # Genre: keyword preview; the pipeline asks the local model (12 of 12 right in testing).
    genre_scores = pl.score_genres(lib, video, sample, niche_id)
    if force_genre:
        genre_id, genre_how = force_genre, "chosen by you"
    elif genre_scores and genre_scores[0]["points"] > 0:
        genre_id = genre_scores[0]["genre"]
        genre_how = "preview from keywords: " + "; ".join(genre_scores[0]["clues"])
    else:
        genre_id, genre_how = fallbacks["genre"], "no clues found"
    runner_up = next((g for g in genre_scores[1:] if g["points"] > 0), None)

    if niche_id and not force_genre:
        unrestricted = pl.score_genres(lib, video, sample, None)
        best = unrestricted[0] if unrestricted and unrestricted[0]["points"] >= 3 else None
        if best and best["genre"] not in pl.genre_options(lib, niche_id):
            notes.append(
                f"This video looks most like '{lib.genres[best['genre']]['name']}', which the {lib.niches[niche_id]['name']} "
                "niche does not post. Check that it belongs in this niche."
            )

    status = video.get("rights_status") or "unknown"
    cleared = status == "approved"
    if not cleared:
        notes.insert(0, f"Rights status is '{status}'. Do not download or clip this video until it is approved with recorded proof.")

    vertical = vertical or pl.is_vertical(lib, probe)
    defaults = pl.resolve_edit_defaults(lib, format_id, genre_id, niche_id, vertical)

    # Prompt sizes, as the pipeline would build them.
    duration = parse_duration(video.get("duration_seconds"))
    cfg = lib.taxonomy["shortlist"]
    lines = _lines_from_text(lib, transcript, duration)
    if lines:
        windows = pl.make_windows(lib, lines)
        window_count = len(windows)
        shortlist_tokens = max(
            pl.build_shortlist(lib, genre_id, w, title=video.get("title", ""), niche_id=niche_id).meta["tokens"] for w in windows
        )
    else:
        window_count = math.ceil((duration or 0) / (cfg["window_s"] - cfg["overlap_s"])) if duration else None
        shortlist_tokens = None
    preview_source = {**video, "rights_status": None}  # size preview only; nothing is processed
    final = pl.build_final_pick(lib, format_id, genre_id, preview_source, lines or [], [], niche_id=niche_id, vertical=vertical)
    formats_rules = pl.classify_format_by_rules(lib, video, probe, sample, niche_id)
    prompts = [
        ("Classify format", "rules" + ("" if formats_rules["decided"] else ", then local Llama"), "classify_format", None),
        (
            "Classify genre",
            "local Llama",
            "classify_genre",
            pl.build_classify_genre(lib, video, [sample or "..."], format_id, niche_id).meta["tokens"],
        ),
        (
            "Shortlist moments",
            f"local Llama × {window_count if window_count else 'one per 2-minute window'}",
            "shortlist",
            shortlist_tokens,
        ),
        ("Screen candidates", "Claude, only if more than 15", "screen", None),
        ("Final pick", "Claude", "final_pick", final.meta["tokens"]),
        ("Repair", "Claude, only if the check fails", "repair", None),
    ]
    return {
        "video": video,
        "niche": niche_id,
        "format": format_id,
        "format_how": format_how,
        "format_scores": format_scores[:3],
        "genre": genre_id,
        "genre_how": genre_how,
        "genre_runner_up": runner_up,
        "cleared": cleared,
        "notes": notes,
        "defaults": defaults,
        "max_clips": pl.max_clips_for(lib, {"duration_seconds": duration}),
        "prompts": prompts,
        "final_pick_system": final.system,
        "youtube_category": pl.youtube_category(lib, genre_id, niche_id),
    }


def _sentence(text: str) -> str:
    return text[:1].upper() + text[1:] if text else text


def _list(items: list[str]) -> str:
    return "\n".join(f"- {item}" for item in items) if items else "- none"


def brief_markdown(lib: pl.Library, brief: dict[str, Any], show_prompt: bool = False) -> str:
    video, d = brief["video"], brief["defaults"]
    fmt, gen = lib.formats[brief["format"]], lib.genres[brief["genre"]]
    niche = lib.niches[brief["niche"]] if brief["niche"] else None
    style = lib.caption_styles.get(d["caption_style"], {})
    brand = d.get("brand") or {}
    out = [f"# Clip brief: {pl._clean(video.get('title'), 120) or 'untitled video'}", ""]
    if not brief["cleared"]:
        out += [f"> **Not cleared to clip.** {brief['notes'][0]}", ""]
    out += ["## Routing", ""]
    if niche:
        allowed = ", ".join(f"`{g}`" for g in niche["allowed_genres"])
        out.append(f"- **Niche:** {niche['name']} (`{niche['id']}`). Posts: {allowed}. Writes in {niche['language']['write']}.")
    else:
        out.append("- **Niche:** none given, so every genre is possible and the default voice is used.")
    out.append(f"- **Format:** {fmt['name']} (`{fmt['id']}`). {_sentence(brief['format_how'])}.")
    if len(brief["format_scores"]) > 1:
        out.append("  Runners-up: " + ", ".join(f"`{s['format']}` {s['points']} pts" for s in brief["format_scores"][1:]))
    out.append(f"- **Genre:** {gen['name']} (`{gen['id']}`). {_sentence(brief['genre_how'])}.")
    if brief["genre_runner_up"]:
        r = brief["genre_runner_up"]
        out.append(f"  Runner-up: `{r['genre']}` {r['points']} pts.")
    for note in brief["notes"][(0 if brief["cleared"] else 1) :]:
        out.append(f"- **Check:** {note}")

    trim = d["silence_trim"]
    punch = d["punch_in"]
    out += [
        "",
        "## How the clips will be cut",
        "",
        (
            f"- **Clips from this video:** up to {brief['max_clips']}, each {d['length_s']['ideal'][0]}–{d['length_s']['ideal'][1]} s "
            f"(never under {d['length_s']['min']} or over {d['length_s']['max']} s)."
        ),
        f"- **Edit style:** {lib.edit_styles[d['edit_style']]['name']} (`{d['edit_style']}`): {lib.edit_styles[d['edit_style']]['summary']}",
        f"- **Layout:** `{d['layout']}` by default; also {', '.join(f'`{x}`' for x in d['allowed_layouts'] if x != d['layout']) or 'nothing else'}.",
        f"- **Captions:** `{d['caption_style']}` ({style.get('description', '')})"
        + (
            f" in the niche's colours: highlight #{brand.get('caption_highlight_color')}, emphasis #{brand.get('emphasis_color')}."
            if brand
            else "."
        ),
        f"- **Pacing:** silence trim {trim['level']}"
        + (f" (gaps over {trim['threshold_ms']} ms)" if trim["enabled"] else "")
        + f"; punch-in zooms {punch['level']}.",
    ]
    if d["notes"]:
        out.append("- **For this format + genre pair:** " + " ".join(d["notes"]))
    look_for = list(gen["shortlist"]["look_for"]) + (niche.get("extra_look_for", []) if niche else [])
    avoid = list(gen["avoid"]) + (niche.get("extra_avoid", []) if niche else [])
    out += [
        "",
        "**Moments to look for**",
        _list(look_for),
        "",
        "**Never clip**",
        _list(avoid + fmt["pitfalls"]),
        "",
        "**How each clip opens**",
        _list([f"{h['pattern']} ({h['example']})" for h in gen["hook_formulas"]]),
        "",
        f"**Ending:** {gen['ending']}",
        "",
        f"**Hook card:** {gen['hook_card']['rule']} Examples: " + ", ".join(f'"{e}"' for e in gen["hook_card"]["examples"]),
        "",
        f"**Annotations (our added value):** {gen['annotations']['rule']}",
    ]

    hashtags_always = niche["hashtags"]["always"] if niche else []
    pool = niche["hashtags"]["pool"] if niche else []
    out += [
        "",
        "## How the clips will be packaged",
        "",
        "- **Title:** "
        + "; ".join(gen["title"]["patterns"])
        + f" (max {gen['title']['max_chars']} characters)."
        + (" " + " ".join(niche.get("title_rules", [])) if niche and niche.get("title_rules") else ""),
        f"- **Caption:** {gen['caption']['pattern']}"
        + (" " + " ".join(niche.get("caption_rules", [])) if niche and niche.get("caption_rules") else ""),
        f"- **Voice:** {niche['voice']}" if niche else f"- **Voice:** {gen['audience_intent']}",
        f"- **Hashtags (max 5):** always {' '.join(hashtags_always) or 'none'}; then from {' '.join(pool or gen['hashtags']['seeds'])}.",
        f"- **YouTube:** category {brief['youtube_category']} ({pl.YOUTUBE_CATEGORIES[brief['youtube_category']]}), tags from the hashtags"
        + (", the niche tags" if niche and niche.get("youtube_tags") else "")
        + " and the creator's name.",
        f"- **Instagram:** cover frame at {lib.taxonomy['packaging']['instagram_cover_ms']} ms (hook card visible); shared to feed.",
    ]
    licence = video.get("license_type")
    if licence in lib.taxonomy["credit_templates"]:
        out.append(f"- **Credit line added to every post:** {pl.credit_line(lib, video)}")
    else:
        out.append("- **Credit line:** set when the source's licence is recorded.")
    if niche and niche.get("post_footer"):
        out.append(f"- **Footer:** {niche['post_footer']}")

    out += ["", "## Prompts the pipeline will run", "", "| Step | Model | Template | Size |", "|---|---|---|---|"]
    for step, model, template, tokens in brief["prompts"]:
        size = f"about {tokens:,} tokens" if tokens else "-"
        if template == "final_pick" and tokens:
            size += " + the candidates"
        out.append(f"| {step} | {model} | `{template}` | {size} |")
    if niche and niche.get("supply"):
        supply = niche["supply"]
        out += [
            "",
            f"**Where this niche's material comes from:** open content {supply['open_content']}, campaigns {supply['campaigns']}. {supply['notes']}",
        ]
    if show_prompt:
        out += ["", "## Final-pick system prompt", "", "```", brief["final_pick_system"], "```"]
    return "\n".join(out) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m clipper.brief", description="Show which prompts a video gets, and why.")
    parser.add_argument("--niche", help="niche id (see --list-niches)")
    parser.add_argument("--title", default="")
    parser.add_argument("--description", default="")
    parser.add_argument("--channel", default="")
    parser.add_argument("--duration", help="seconds or h:mm:ss")
    parser.add_argument("--url", default="")
    parser.add_argument("--rights", default="unknown", choices=["approved", "pending", "rejected", "unknown"])
    parser.add_argument("--licence", "--license", dest="licence", choices=list(pl.load_library().taxonomy["credit_templates"]))
    parser.add_argument("--transcript", help="plain-text transcript file (optional, improves the routing)")
    parser.add_argument(
        "--input",
        help="JSON file with video fields (title, description, channel, duration_seconds, url, rights_status, license_type, transcript, probe)",
    )
    parser.add_argument("--format", dest="force_format", help="force a format id")
    parser.add_argument("--genre", dest="force_genre", help="force a genre id")
    parser.add_argument("--vertical", action="store_true", help="the source is already vertical")
    parser.add_argument("--show-prompt", action="store_true", help="also print the composed final-pick system prompt")
    parser.add_argument("--json", action="store_true", help="print the brief as JSON")
    parser.add_argument("--list-niches", action="store_true")
    args = parser.parse_args(argv)
    lib = pl.load_library()

    if args.list_niches:
        for nid, niche in sorted(lib.niches.items()):
            supply = niche.get("supply", {})
            print(
                f"{nid:<26} {niche['name']:<34} genres: {', '.join(niche['allowed_genres']):<55} open: {supply.get('open_content', '?'):<6} campaigns: {supply.get('campaigns', '?')}"
            )
        return 0

    data: dict[str, Any] = {}
    if args.input:
        with open(args.input, encoding="utf-8") as handle:
            data = json.load(handle)
    video = {
        "title": data.get("title", args.title),
        "description": data.get("description", args.description),
        "creator": data.get("channel") or data.get("creator") or args.channel,
        "duration_seconds": parse_duration(data.get("duration_seconds", args.duration)),
        "url": data.get("url", args.url),
        "rights_status": data.get("rights_status", None if args.rights == "unknown" else args.rights),
        "license_type": data.get("license_type", args.licence),
    }
    if not (video["title"] or video["description"] or args.transcript or data.get("transcript")):
        parser.error("give at least a --title, --description or --transcript")
    transcript = data.get("transcript", "")
    if args.transcript:
        with open(args.transcript, encoding="utf-8") as handle:
            transcript = handle.read()
    brief = make_brief(
        lib, video, args.niche or data.get("niche"), transcript, data.get("probe"), args.force_format, args.force_genre, args.vertical
    )
    if args.json:
        print(json.dumps({k: v for k, v in brief.items() if k != "final_pick_system"}, indent=2, ensure_ascii=False))
    else:
        sys.stdout.write(brief_markdown(lib, brief, args.show_prompt))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
