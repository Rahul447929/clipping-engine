"""Render the whole prompt library as one local, read-only HTML page.

    uv run python -m clipper.playbook_view            # writes build/playbook.html
    uv run python -m clipper.playbook_view --out x.html

The page is generated from the files in clipper/prompts, so re-run it after
every edit. It needs no network and is never published anywhere.
"""

from __future__ import annotations

import argparse
import html
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from clipper import prompt_library as pl

REPO = Path(__file__).resolve().parent.parent
DEFAULT_OUT = REPO / "build" / "playbook.html"

STAGES = [
    (
        "1",
        "Classify format",
        "Scoring rules, local Llama only if unclear",
        "classify_format",
        "How the video is filmed. Decides layout and cutting.",
    ),
    ("2", "Classify genre", "Local Llama", "classify_genre", "What the audience comes for. Decides moments, hooks, length, captions."),
    (
        "3",
        "Shortlist",
        "Local Llama, once per 2-minute window",
        "shortlist",
        "Finds up to 3 moments per window using the genre's signals; 5-6 scores wait in reserve.",
    ),
    ("4", "Merge", "Code", None, "Votes across windows, joins neighbours, drops invented quotes, fills the first set to 10 candidates."),
    ("5", "Screen", "Claude, only if more than 20 candidates", "screen", "Keeps the 15 worth a full look."),
    (
        "6",
        "Judge",
        "Claude, deeper reasoning",
        "judge",
        "Scores every candidate, applies the gates, keeps the best 5, routes each to YouTube, Instagram or both.",
    ),
    ("7", "Final pick", "Claude", "final_pick", "Writes the cut, captions, story layer and motion for each winner."),
    ("8", "Check and repair", "Code, then Claude once", "repair", "About 40 checks; precise errors go back for one repair round."),
    ("9", "Post text", "Code", None, "Appends the licence credit and the hashtags."),
]


def judge_section(lib: pl.Library) -> str:
    """The judge's rubric, gates and genre lenses."""
    from clipper import judge as jd

    judge = jd.load_judge()
    rubric = judge.rubric
    weights = rubric["weights"]
    rows = "".join(
        f"<tr><td><code>{esc(key)}</code><br><span class=small>{esc(crit['name'])}</span></td><td>{weights['youtube'][key]}</td>"
        f"<td>{weights['instagram'][key]}</td><td>{esc(crit['question'])}<div class=small>"
        + "<br>".join(f"<b>{esc(band)}</b> {esc(text)}" for band, text in crit["anchors"].items())
        + f"</div></td><td class=small>{esc(crit['evidence'])}</td></tr>"
        for key, crit in rubric["criteria"].items()
    )
    rows += (
        f"<tr><td><code>length_fit</code><br><span class=small>computed</span></td><td>{weights['youtube']['length_fit']}</td>"
        f"<td>{weights['instagram']['length_fit']}</td><td colspan=2 class=small>YouTube "
        + ", ".join(f"{a}-{b if b < 9999 else '+'} s: {sc}" for a, b, sc in rubric["length_fit"]["youtube"])
        + "<br>Instagram "
        + ", ".join(f"{a}-{b if b < 9999 else '+'} s: {sc}" for a, b, sc in rubric["length_fit"]["instagram"])
        + "</td></tr>"
    )
    gates = "".join(
        f"<tr><td><code>{esc(g)}</code></td><td>{esc(v['applies'])}</td><td>{esc(v['rule'])}</td></tr>" for g, v in rubric["gates"].items()
    )
    lenses = "".join(
        f"<tr><td><code>{esc(name)}</code></td><td>{esc(lens['in_point'])}</td><td>{esc(lens['out_point'])}</td>"
        f"<td>{bullets(lens['reject'])}</td><td class=small>{esc(lens['evidence'])}</td></tr>"
        for name, lens in judge.lenses.items()
    )
    return (
        f"<p>Claude judges every candidate from the local model, keeps up to {rubric['keep']} with at least {rubric['min_total']} "
        f"on their best platform, and recommends both platforms when the totals are within {rubric['route_margin']} points. "
        f"Effort: <code>{esc(rubric['run']['effort'])}</code>. Source: <code>judge/</code>, evidence in "
        "<code>reports/Shorts and Reels clip ranking.md</code>. Every weight is a starting value to re-fit on real results.</p>"
        f"<div class=tablewrap><table><thead><tr><th>Criterion</th><th>YouTube</th><th>Instagram</th><th>Question and anchors</th>"
        f"<th>Evidence</th></tr></thead><tbody>{rows}</tbody></table></div>"
        f"<h3>Hard gates</h3><div class=tablewrap><table><thead><tr><th>Gate</th><th>Blocks</th><th>Rule</th></tr></thead><tbody>{gates}</tbody></table></div>"
        f"<h3>Genre lenses</h3><div class=tablewrap><table><thead><tr><th>Genre</th><th>Strong start</th><th>Strong end</th><th>Reject</th>"
        f"<th>Evidence</th></tr></thead><tbody>{lenses}</tbody></table></div>"
        f"<h3>What the feeds reward</h3>{markdown(judge.platforms)}"
    )


def transform_section(lib: pl.Library) -> str:
    """The story layer and the motion layer."""
    tr = lib.transformations
    story, motion = tr["story"], tr["motion"]
    frames = "".join(
        f"<tr><td><code>{esc(fid)}</code></td><td>{esc(f['use_for'])}</td><td>{esc(f['hook'])}</td>"
        f"<td>{chips(f['beats'])}</td><td>{chips(f['takeaway'])}</td></tr>"
        for fid, f in story["frames"].items()
    )
    kinds = "".join(f"<tr><td><code>{esc(k)}</code></td><td>beat</td><td>{esc(v)}</td></tr>" for k, v in story["beat_kinds"].items())
    kinds += "".join(
        f"<tr><td><code>{esc(k)}</code></td><td>takeaway</td><td>{esc(v)}</td></tr>" for k, v in story["takeaway_kinds"].items()
    )
    groups = "".join(
        f"<tr><td><b>{esc(group)}</b></td><td>"
        + "<br>".join(f"<code>{esc(k)}</code> {esc(v)}" for k, v in motion[group].items())
        + "</td></tr>"
        for group in ("text", "camera", "impact", "grade", "extras")
    )
    presets = "".join(
        f'<tr><td><a href="#style-{esc(sid)}"><code>{esc(sid)}</code></a></td><td>{esc(p["energy"])}</td><td>{chips(p["frames"])}</td>'
        f"<td><code>{esc(p['text'])}</code></td><td><code>{esc(p['camera'])}</code></td><td>{chips(p['impact'])}</td>"
        f"<td><code>{esc(p['grade'])}</code></td><td>{'yes' if p['progress_bar'] else '-'}</td></tr>"
        for sid, p in tr["style_presets"].items()
    )
    return (
        "<p>The <b>story layer</b> makes each clip ours (commentary, context and analysis written for that clip); the "
        "<b>motion layer</b> buys attention in the first seconds. Source: <code>shared/transformations.yaml</code>.</p>"
        f"<h3>Story frames</h3><div class=tablewrap><table><thead><tr><th>Frame</th><th>Use for</th><th>Hook</th><th>Beats</th>"
        f"<th>Takeaway</th></tr></thead><tbody>{frames}</tbody></table></div>"
        f"<h3>Beat and takeaway kinds</h3><div class=tablewrap><table><tbody>{kinds}</tbody></table></div>"
        f"<h3>Rules</h3>{bullets(story['rules'])}"
        f"<h3>Motion vocabulary</h3><div class=tablewrap><table><tbody>{groups}</tbody></table></div>"
        f"<h3>Defaults per edit style</h3><div class=tablewrap><table><thead><tr><th>Style</th><th>Energy</th><th>Frames</th><th>Text</th>"
        f"<th>Camera</th><th>Impact</th><th>Grade</th><th>Progress bar</th></tr></thead><tbody>{presets}</tbody></table></div>"
        f"<h3>The first second</h3>{bullets(tr['stopper'])}"
    )


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def inline(text: str) -> str:
    """Escape, then apply a few inline markdown rules."""
    out = html.escape(str(text), quote=False)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', out)
    return out


def markdown(text: str) -> str:
    """A small markdown renderer: headings, lists, tables, code fences, paragraphs."""
    out: list[str] = []
    para: list[str] = []
    items: list[str] = []
    list_tag = ""
    table: list[str] = []
    code: list[str] | None = None

    def flush() -> None:
        nonlocal para, items, list_tag, table
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para = []
        if items:
            out.append(f"<{list_tag}>" + "".join(f"<li>{inline(i)}</li>" for i in items) + f"</{list_tag}>")
            items, list_tag = [], ""
        if table:
            rows = [
                [c.strip() for c in row.strip().strip("|").split("|")]
                for row in table
                if not re.match(r"^\|?\s*-", row.strip().strip("|").strip())
            ]
            if rows:
                head = "".join(f"<th>{inline(c)}</th>" for c in rows[0])
                body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in row) + "</tr>" for row in rows[1:])
                out.append(f'<div class="tablewrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
            table = []

    for raw in text.splitlines():
        line = raw.rstrip()
        if code is not None:
            if line.startswith("```"):
                out.append(f"<pre>{esc(chr(10).join(code))}</pre>")
                code = None
            else:
                code.append(raw)
            continue
        if line.startswith("```"):
            flush()
            code = []
            continue
        heading = re.match(r"^(#{1,4})\s+(.*)$", line)
        bullet = re.match(r"^\s*[-*]\s+(.*)$", line)
        number = re.match(r"^\s*\d+\.\s+(.*)$", line)
        if heading:
            flush()
            level = min(len(heading.group(1)) + 2, 6)
            out.append(f"<h{level}>{inline(heading.group(2))}</h{level}>")
        elif line.startswith("|"):
            if para or items:
                flush()
            table.append(line)
        elif bullet or number:
            tag = "ul" if bullet else "ol"
            if para or table or (items and tag != list_tag):
                flush()
            list_tag = tag
            items.append((bullet or number).group(1))
        elif not line.strip():
            flush()
        elif items and raw.startswith("  "):
            items[-1] += " " + line.strip()
        else:
            if items or table:
                flush()
            para.append(line.strip())
    flush()
    if code is not None:
        out.append(f"<pre>{esc(chr(10).join(code))}</pre>")
    return "\n".join(out)


def bullets(items: list[str]) -> str:
    return "<ul>" + "".join(f"<li>{inline(i)}</li>" for i in items) + "</ul>" if items else '<p class="muted">None</p>'


def chips(items: list[str], cls: str = "chip") -> str:
    return "".join(f'<span class="{cls}">{esc(i)}</span>' for i in items) or '<span class="muted">none</span>'


def length_bar(length: dict[str, Any], ceiling: int = 180) -> str:
    lo, hi = length["ideal"]
    pct = lambda v: f"{100 * v / ceiling:.1f}%"
    return (
        f'<div class="lenbar" title="min {length["min"]} s, ideal {lo}-{hi} s, max {length["max"]} s">'
        f'<span class="lenrange" style="left:{pct(length["min"])};width:{pct(length["max"] - length["min"])}"></span>'
        f'<span class="lenideal" style="left:{pct(lo)};width:{pct(hi - lo)}"></span>'
        f'<span class="lenmark" style="left:{pct(60)}"></span></div>'
        f'<div class="lenlabel">{length["min"]}–{length["max"]} s · ideal {lo}–{hi} s</div>'
    )


def weights(weights_map: dict[str, float]) -> str:
    rows = []
    for key in pl.SCORE_KEYS:
        value = weights_map[key]
        rows.append(
            f'<div class="wrow"><span>{key}</span><span class="wbar"><span style="width:{value * 250:.0f}%"></span></span>'
            f"<span>{round(value * 100)}%</span></div>"
        )
    return '<div class="weights">' + "".join(rows) + "</div>"


def field(label: str, body: str) -> str:
    return f'<div class="field"><div class="flabel">{esc(label)}</div><div class="fbody">{body}</div></div>'


def genre_card(gen: dict[str, Any], lib: pl.Library) -> str:
    style = lib.caption_styles[gen["caption_style"]]
    types = "".join(f"<li><code>{esc(m['name'])}</code> {inline(m['description'])}</li>" for m in gen["moment_types"])
    hooks = "".join(f'<li>{inline(h["pattern"])}<div class="ex">{inline(h["example"])}</div></li>' for h in gen["hook_formulas"])
    summary = (
        f'<span class="cname">{esc(gen["name"])}</span>'
        f'<span class="cmeta"><code>{esc(gen["id"])}</code> · {gen["length_s"]["ideal"][0]}–{gen["length_s"]["ideal"][1]} s · '
        f"{esc(gen['caption_style'])} · trim {esc(gen['pacing']['silence_trim'])}</span>"
    )
    body = "".join(
        [
            f'<p class="lead">{inline(gen["summary"])}</p>',
            field("Why people watch and share", inline(gen["audience_intent"])),
            '<div class="grid2">',
            field("Length", length_bar(gen["length_s"])),
            field("Score weights", weights(gen["score_weights"])),
            "</div>",
            '<div class="grid2">',
            field("Shortlist: look for (read by Llama)", bullets(gen["shortlist"]["look_for"])),
            field("Shortlist: skip", bullets(gen["shortlist"]["skip"])),
            "</div>",
            field("Moment types", f"<ul>{types}</ul>"),
            field("How to open", f"<ul>{hooks}</ul>"),
            '<div class="grid2">',
            field("Shape of a good clip", bullets(gen["structure"])),
            field("Ending", inline(gen["ending"])),
            "</div>",
            '<div class="grid2">',
            field("Hook card", inline(gen["hook_card"]["rule"]) + "<div>" + chips(gen["hook_card"]["examples"], "chip card") + "</div>"),
            field(
                "Annotations", inline(gen["annotations"]["rule"]) + "<div>" + chips(gen["annotations"]["examples"], "chip note") + "</div>"
            ),
            "</div>",
            field("Emphasis words", inline(gen["emphasis_words"])),
            '<div class="grid2">',
            field(
                f"Title (max {gen['title']['max_chars']} chars)",
                bullets(gen["title"]["patterns"]) + '<div class="ex">' + "<br>".join(esc(e) for e in gen["title"]["examples"]) + "</div>",
            ),
            field("Caption", inline(gen["caption"]["pattern"]) + f'<pre class="small">{esc(gen["caption"]["example"])}</pre>'),
            "</div>",
            '<div class="grid2">',
            field("Hashtag seeds", chips(gen["hashtags"]["seeds"])),
            field(
                "Pacing and captions",
                f"Silence trim <b>{esc(gen['pacing']['silence_trim'])}</b> · punch-in <b>{esc(gen['pacing']['punch_in'])}</b> · "
                f'caption style <b>{esc(gen["caption_style"])}</b> <span class="muted">({esc(style["description"])})</span>'
                + (f" · audio signals {chips(gen['moment_signals'])}" if gen["moment_signals"] else ""),
            ),
            "</div>",
            '<div class="grid2">',
            field("Ways we add real value", bullets(gen["value_add"])),
            field("Avoid", bullets(gen["avoid"])),
            "</div>",
            field(
                "Classifier clues",
                "Title: " + chips(gen["classify_cues"]["metadata"]) + "<br>Speech: " + chips(gen["classify_cues"]["transcript"]),
            ),
        ]
    )
    return f'<details class="card" id="genre-{esc(gen["id"])}"><summary>{summary}</summary><div class="cbody">{body}</div></details>'


def format_card(fmt: dict[str, Any], lib: pl.Library) -> str:
    cues = fmt["classify_cues"]
    layouts = "".join(
        f"<li><code>{esc(lid)}</code>{' <b>default</b>' if lid == fmt['default_layout'] else ''} "
        f'<span class="muted">{esc(lib.layouts[lid]["use_when"])}</span></li>'
        for lid in fmt["allowed_layouts"]
    )
    rules = "".join(f"<li><code>{esc(r['when'])}</code> → +{r['points']}</li>" for r in cues.get("probe_rules", []))
    summary = (
        f'<span class="cname">{esc(fmt["name"])}</span>'
        f'<span class="cmeta"><code>{esc(fmt["id"])}</code> · {esc(fmt["default_layout"])} · {esc(fmt["caption_style"])}'
        f"{' · picture-first' if fmt['visual_first'] else ''}</span>"
    )
    body = "".join(
        [
            f'<p class="lead">{inline(fmt["summary"])}</p>',
            '<div class="grid2">',
            field("Layouts", f"<ul>{layouts}</ul>"),
            field("Layout rules", bullets(fmt["layout_rules"])),
            "</div>",
            '<div class="grid2">',
            field("Cutting", bullets(fmt["cut_rules"])),
            field("Watch out for", bullets(fmt["pitfalls"])),
            "</div>",
            field(
                "Effects",
                f"Caption style <b>{esc(fmt['caption_style'])}</b>{' (keeps its own style over the genre)' if fmt['visual_first'] else ' (the genre may override)'} · "
                f"silence trim {'allowed' if fmt['silence_trim_allowed'] else '<b>off</b>'} · "
                f"punch-ins {'allowed' if fmt['punch_in_allowed'] else '<b>off</b>'}",
            ),
            field(
                "How it is recognised",
                f"<p>{inline(cues['looks_like'])}</p>"
                + "Title words: "
                + chips(cues["metadata"])
                + "<br>Speech keywords: "
                + chips(cues.get("speech_keywords", []))
                + (f"<br>Picture rules:<ul>{rules}</ul>" if rules else ""),
            ),
        ]
    )
    return f'<details class="card" id="format-{esc(fmt["id"])}"><summary>{summary}</summary><div class="cbody">{body}</div></details>'


def style_card(style: dict[str, Any], lib: pl.Library) -> str:
    hook = style["hook"]
    caption = lib.caption_styles[style["caption_style"]]
    learned = "".join(
        f'<li><a href="https://www.youtube.com/shorts/{esc(sid)}" target="_blank" rel="noopener">{esc(item["channel"])}</a> '
        f'<span class="muted">{esc(item["market"])} · {esc(_likes(item["likes"]))} likes · {esc(item["seconds"])} s</span>'
        f'<div class="ex">{esc(item["notes"])}</div></li>'
        for sid in style["learned_from"]
        if (item := lib.research.get(sid))
    )
    routes = [
        " + ".join(filter(None, [", ".join(r.get("genres", [])), ", ".join(r.get("formats", []))])) or "default"
        for r in lib.taxonomy.get("style_routing", [])
        if r["style"] == style["id"]
    ]
    niches = [n["name"] for n in lib.niches.values() if n.get("edit_style") == style["id"]]
    colour = {
        "keyword": f"Accent colour only on the payoff word, name or number (at most {style['max_accents']} per clip)",
        "speaker": "Colour shows who is speaking",
        "none": "No colour",
        "active": "Word-by-word highlight",
    }[style["colour_policy"]]
    summary = (
        f'<span class="cname">{esc(style["name"])}</span>'
        f'<span class="cmeta"><code>{esc(style["id"])}</code> · {esc(style["caption_style"])} · {esc(hook["type"])} · '
        f"{len(style['learned_from'])} studied Shorts</span>"
    )
    body = "".join(
        [
            f'<p class="lead">{inline(style["summary"])}</p>',
            field("Learned from", f"<ul>{learned}</ul>"),
            '<div class="grid2">',
            field(
                "Hook card",
                f"<b>{esc(hook['type'])}</b>, {esc('whole clip' if hook['seconds'] == 'whole' else str(hook['seconds']) + ' s')}. {inline(hook['rule'])}"
                + "<div>"
                + chips(hook["examples"], "chip card")
                + "</div>",
            ),
            field(
                "Captions",
                f"<b>{esc(style['caption_style'])}</b>: {esc(caption['description'])}<br>{esc(colour)}"
                + f"<br>Framing tightness {style['framing']['tightness']} · fillers {'cut' if style['remove_fillers'] else 'kept (timing)'}",
            ),
            "</div>",
            '<div class="grid2">',
            field("Annotations", inline(style["annotations"]["rule"])),
            field("Cutaways", inline(style["cutaways"])),
            "</div>",
            '<div class="grid2">',
            field("Shape", bullets(style["structure"])),
            field("Ending and title", inline(style["ending"]) + "<br><br>" + inline(style["title"])),
            "</div>",
            '<div class="grid2">',
            field("Used for", bullets(routes + [f"niche: {n}" for n in niches])),
            field("Avoid", bullets(style["avoid"])),
            "</div>",
        ]
    )
    return f'<details class="card" id="style-{esc(style["id"])}"><summary>{summary}</summary><div class="cbody">{body}</div></details>'


def _likes(n: Any) -> str:
    n = int(n or 0)
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{round(n / 1e3)}K"


def niche_card(niche: dict[str, Any], lib: pl.Library) -> str:
    brand = niche.get("brand", {})
    card = brand.get("hook_card", {})
    supply = niche.get("supply", {})
    swatches = "".join(
        f'<span class="swatch" style="background:#{esc(brand[key])}" title="{esc(label)} #{esc(brand[key])}"></span>'
        for key, label in (("caption_highlight_color", "caption highlight"), ("emphasis_color", "emphasis"))
        if key in brand
    )
    if card:
        swatches += f'<span class="chip" style="background:#{esc(card["box_color"])};color:#{esc(card["text_color"])};font-weight:600">Hook card</span>'
    genres = "".join(
        f'<a class="chip link" href="#genre-{esc(g)}">{esc(g)}{" ★" if g == niche["default_genre"] else ""}</a>'
        for g in niche["allowed_genres"]
    )
    formats = "".join(f'<a class="chip link" href="#format-{esc(f)}">{esc(f)}</a>' for f in niche.get("usual_formats", []))
    category = pl.youtube_category(lib, niche["default_genre"], niche["id"])
    summary = (
        f'<span class="cname">{esc(niche["name"])}</span>'
        f'<span class="cmeta"><code>{esc(niche["id"])}</code> · {esc(niche["language"]["write"])} · '
        f"open {esc(supply.get('open_content', '?'))} · campaigns {esc(supply.get('campaigns', '?'))}</span>"
    )
    body = "".join(
        [
            f'<p class="lead">{inline(niche["summary"])}</p>',
            '<div class="grid2">',
            field("Genres (★ = default)", genres),
            field("Usual formats", formats or '<span class="muted">any</span>'),
            "</div>",
            '<div class="grid2">',
            field("Audience", inline(niche["audience"])),
            field("Voice", inline(niche["voice"])),
            "</div>",
            '<div class="grid2">',
            field("Look", swatches or '<span class="muted">default colours</span>'),
            field(
                "Hashtags",
                "Always: " + chips(niche["hashtags"]["always"]) + "<br>Pool: " + chips(niche["hashtags"]["pool"]),
            ),
            "</div>",
            '<div class="grid2">',
            field("Also look for", bullets(niche.get("extra_look_for", []))),
            field("Never post", bullets(niche.get("extra_avoid", []))),
            "</div>",
            '<div class="grid2">',
            field("Title rules", bullets(niche.get("title_rules", []))),
            field("Caption rules", bullets(niche.get("caption_rules", []))),
            "</div>",
            field(
                "Packaging",
                f"YouTube category {category} ({esc(pl.YOUTUBE_CATEGORIES[category])}) · tags {chips(niche.get('youtube_tags', []))}"
                + (f"<br>Footer: {esc(niche['post_footer'])}" if niche.get("post_footer") else ""),
            ),
            field("Where approved material comes from", inline(supply.get("notes", "Not recorded."))),
        ]
    )
    return f'<details class="card" id="niche-{esc(niche["id"])}"><summary>{summary}</summary><div class="cbody">{body}</div></details>'


def phone(style_id: str, style: dict[str, Any], cards: dict[str, Any]) -> str:
    scale = 1 / 6
    hook = cards.get("hook_card", {})
    words = ["THE", "BEST", "WAY"] if style["uppercase"] else ["The", "best", "way"]
    shadow = style["outline_px"] * scale
    stroke = f"-1px -1px 0 #{style['outline_color']},1px -1px 0 #{style['outline_color']},-1px 1px 0 #{style['outline_color']},1px 1px 0 #{style['outline_color']}"
    if shadow < 0.5:
        stroke = "none"
    spans = [
        f'<span style="color:#{style["text_color"]}">{words[0]}</span>',
        f'<span style="color:#{style["highlight_color"]}">{words[1]}</span>',
        f'<span style="color:#{style["emphasis_color"]}">{words[2]}</span>',
    ]
    return (
        f'<figure class="phonewrap"><div class="phone">'
        f'<div class="zone ztop"></div><div class="zone zbottom"></div><div class="zone zright"></div>'
        f'<div class="hookcard" style="top:{hook.get("position_from_top_px", 300) * scale:.0f}px;color:#{hook.get("text_color", "000000")};'
        f'background:#{hook.get("box_color", "FFFFFF")}">Hook card</div>'
        f'<div class="cap" style="bottom:{style["margin_v_px"] * scale:.0f}px;font-size:{style["size_px"] * scale:.1f}px;'
        f"font-family:'{esc(style['font'])}',{'Impact,' if 'Anton' in style['font'] else ''}system-ui,sans-serif;text-shadow:{stroke}\">"
        f"{' '.join(spans)}</div></div>"
        f'<figcaption><code>{esc(style_id)}</code><br><span class="muted">{esc(style["description"])}</span><br>'
        f'<span class="small">{esc(style["font"])} · {style["size_px"]} px · {style["words_per_chunk"][0]}–{style["words_per_chunk"][1]} words · '
        f"reveal by {esc(style['reveal'])}</span></figcaption></figure>"
    )


def stats_block(lib: pl.Library) -> str:
    root = lib.root
    files = [p for p in root.rglob("*") if p.is_file()]
    total_words = sum(len(p.read_text(encoding="utf-8").split()) for p in files)
    genres = lib.genres.values()
    tiles = [
        (len(lib.edit_styles), "edit styles"),
        (len(lib.research), "viral Shorts studied"),
        (len(lib.niches), "niche profiles"),
        (len(lib.formats), "format playbooks"),
        (len(lib.genres), "genre playbooks"),
        (len(lib.formats) * len(lib.genres), "format × genre pairs"),
        (len(lib.templates), "prompt templates"),
        (6, "model calls per source, at most"),
        (sum(len(g["moment_types"]) for g in genres), "moment types"),
        (sum(len(g["hook_formulas"]) for g in genres), "hook formulas"),
        (len(lib.caption_styles), "caption styles"),
        (len(lib.layouts), "layouts"),
        (len(lib.taxonomy.get("combos", [])), "special pairs"),
        (len(files), "files in the library"),
        (f"{total_words:,}", "words in the library"),
    ]
    return '<div class="tiles">' + "".join(f'<div class="tile"><b>{esc(v)}</b><span>{esc(k)}</span></div>' for v, k in tiles) + "</div>"


def render(lib: pl.Library) -> str:
    problems = pl.validate_library(lib)
    tax = lib.taxonomy
    formats = [lib.formats[f] for f in tax["format_order"]]
    genres = [lib.genres[g] for g in tax["genre_order"]]
    defaults = {f: {g: pl.resolve_edit_defaults(lib, f, g) for g in lib.genres} for f in lib.formats}
    pairs_json = json.dumps(
        {
            "defaults": defaults,
            "formats": {f["id"]: f["name"] for f in formats},
            "genres": {g["id"]: g["name"] for g in genres},
        },
        ensure_ascii=False,
    ).replace("</", "<\\/")

    niches = sorted(lib.niches.values(), key=lambda n: n["name"])
    research_rows = "".join(
        f'<tr><td><a href="https://www.youtube.com/shorts/{esc(i["id"])}" target="_blank" rel="noopener">{esc(i["channel"])}</a></td>'
        f"<td>{esc(i['market'])}</td><td>{esc(_likes(i['likes']))}</td><td>{esc(i['seconds'])} s</td>"
        f'<td><a href="#style-{esc(i["style"])}"><code>{esc(i["style"])}</code></a></td><td class="small">{esc(i["notes"])}</td></tr>'
        for i in sorted(lib.research.values(), key=lambda i: -int(i["likes"]))
    )
    research_findings = []
    for path in sorted((lib.root / "research").glob("*.yaml")):
        research_findings += (pl._read_yaml(path) or {}).get("findings", [])
    supply_rank = {"high": 0, "medium": 1, "low": 2, "none": 3}
    niche_rows = "".join(
        f'<tr><td><a href="#niche-{esc(n["id"])}">{esc(n["name"])}</a></td>'
        f"<td>{' '.join(f'<code>{esc(g)}</code>' for g in n['allowed_genres'])}</td>"
        f"<td>{esc(n['language']['write'])}</td>"
        f'<td><span class="lvl lvl-{esc(n.get("supply", {}).get("open_content", "none"))}">{esc(n.get("supply", {}).get("open_content", "?"))}</span></td>'
        f"<td>{esc(n.get('supply', {}).get('campaigns', '?'))}</td></tr>"
        for n in sorted(niches, key=lambda n: (supply_rank.get(n.get("supply", {}).get("open_content"), 9), n["name"]))
    )
    stages = "".join(
        f"<tr><td>{n}</td><td><b>{esc(name)}</b></td><td>{esc(who)}</td><td>{esc(what)}</td>"
        f"<td>{'<a href="#tpl-' + tpl + '">template</a>' if tpl else '<span class=muted>code</span>'}</td></tr>"
        for n, name, who, tpl, what in STAGES
    )
    combos = "".join(
        f'<tr><td><a href="#format-{esc(c["format"])}"><code>{esc(c["format"])}</code></a></td>'
        f'<td><a href="#genre-{esc(c["genre"])}"><code>{esc(c["genre"])}</code></a></td>'
        f"<td>{esc(c.get('layout', '')) or '<span class=muted>-</span>'}</td><td>{esc(c.get('caption_style', '')) or '<span class=muted>-</span>'}</td>"
        f"<td>{bullets(c.get('notes', []))}</td></tr>"
        for c in tax.get("combos", [])
    )
    layouts = "".join(
        f"<tr><td><code>{esc(lid)}</code></td><td>{esc(lay['description'])}</td><td>{esc(lay['use_when'])}</td>"
        f"<td>{'yes' if lay['full_bleed'] else '<b>no</b>'}</td><td>{esc(lay.get('fallback') or '-')}</td></tr>"
        for lid, lay in lib.layouts.items()
    )
    templates = "".join(
        f'<details class="card" id="tpl-{esc(name.split(".")[0])}"><summary><span class="cname">{esc(name)}.md</span>'
        f'<span class="cmeta">{len(text.split())} words</span></summary><div class="cbody">'
        f'<pre class="tpl">{re.sub(r"(\{\{\s*[a-z_]+\s*\}\})", r"<mark>\1</mark>", esc(text))}</pre></div></details>'
        for name, text in sorted(lib.templates.items())
    )
    example_path = lib.root / "examples" / "final_pick__multi_speaker_seated__business_money.md"
    example = (
        f'<details class="card"><summary><span class="cname">Final-pick prompt for a business podcast</span>'
        f'<span class="cmeta">multi_speaker_seated × business_money · as the model receives it</span></summary>'
        f'<div class="cbody"><pre class="tpl">{esc(example_path.read_text(encoding="utf-8"))}</pre></div></details>'
        if example_path.exists()
        else '<p class="muted">No example saved.</p>'
    )
    status = (
        '<span class="ok">Library check passed</span>'
        if not problems
        else f'<span class="bad">{len(problems)} problem(s): ' + "; ".join(esc(p) for p in problems[:5]) + "</span>"
    )
    nav = [
        ("overview", "Overview"),
        ("styles", f"Edit styles ({len(lib.edit_styles)})"),
        ("judge", "The judge"),
        ("transform", "Story and motion"),
        ("research", "Viral Shorts study"),
        ("niches", f"Niches ({len(lib.niches)})"),
        ("explorer", "Pair explorer"),
        ("rules", "Platform rules"),
        ("genres", f"Genres ({len(genres)})"),
        ("formats", f"Formats ({len(formats)})"),
        ("combos", "Special pairs"),
        ("captions", "Captions"),
        ("layouts", "Layouts"),
        ("settings", "Settings"),
        ("templates", f"Prompt templates ({len(lib.templates)})"),
        ("example", "Example prompt"),
    ]
    nav_html = "".join(f'<a href="#{i}">{esc(t)}</a>' for i, t in nav)
    genre_index = "".join(f'<a class="chip link" href="#genre-{esc(g["id"])}">{esc(g["id"])}</a>' for g in genres)
    format_index = "".join(f'<a class="chip link" href="#format-{esc(f["id"])}">{esc(f["id"])}</a>' for f in formats)

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Clipper Prompt Playbook</title>
<style>{CSS}</style></head>
<body>
<header class="top"><div><h1>Clipper prompt playbook</h1>
<p class="muted">Draft for review · generated {datetime.now().strftime("%d %b %Y, %H:%M")} from <code>clipper/prompts</code> · {status}</p></div>
<div class="tools"><input id="q" type="search" placeholder="Search genres, formats, templates" aria-label="Search">
<button id="expand" type="button">Expand all</button></div></header>
<nav class="side">{nav_html}</nav>
<main>
<section id="overview"><h2>Overview</h2>
<p>Every source video is classified on two axes. The <b>format</b> (how it is filmed) decides layout and cutting. The <b>genre</b> (what the audience comes for) decides which moments count, how clips open and end, length, captions, titles and pacing. The pair selects the prompts the clipping agent receives.</p>
{stats_block(lib)}
<h3>Pipeline</h3>
<div class="tablewrap"><table><thead><tr><th>#</th><th>Step</th><th>Who</th><th>What happens</th><th>Prompt</th></tr></thead><tbody>{stages}</tbody></table></div>
<h3>Which rule wins</h3>
<ol><li>Project hard rules (approved rights only, clips start <code>pending</code>, never post, never delete rows)</li><li>Campaign rules for the source</li><li>Platform rules</li><li>Niche profile</li><li>Genre playbook</li><li>Format playbook</li></ol>
<p class="muted">Picture-first formats (gameplay, sport, demos, film scenes) keep their own caption style and can switch off silence trimming and punch-ins.</p>
<p><b>Genres:</b> {genre_index}</p><p><b>Formats:</b> {format_index}</p>
<p class="muted">Re-generate after editing: <code>uv run python -m clipper.playbook_view</code></p>
</section>

<section id="styles"><h2>Edit styles</h2>
<p class="muted">The look and structure of each kind of clip, learned from viral Shorts. Each source gets one style from its genre and format (or its niche's choice); the style sets the captions, colour, hook card, framing and labels. Source: <code>edit_styles/*.yaml</code></p>
{"".join(style_card(lib.edit_styles[s], lib) for s in sorted(lib.edit_styles))}</section>

<section id="judge"><h2>The judge</h2>{judge_section(lib)}</section>
<section id="transform"><h2>Story and motion</h2>{transform_section(lib)}</section>
<section id="research"><h2>Viral Shorts study</h2>
<p class="muted">Shorts watched frame by frame (nothing downloaded), most with 250K+ likes, weighted to the US, UK and Australia. Source: <code>research/</code></p>
<div class="tablewrap"><table><thead><tr><th>Short</th><th>Market</th><th>Likes</th><th>Length</th><th>Style</th><th>What we saw</th></tr></thead><tbody>{research_rows}</tbody></table></div>
<h3>Findings</h3>{bullets(research_findings)}</section>

<section id="niches"><h2>Niche profiles</h2>
<p class="muted">Each account gets one niche profile: which genres it posts, its language, voice, colours and hashtags. Ready-made for {len(lib.niches)} niches; any other niche can be drafted from one line (<code>compose niche_draft</code>, then <code>add-niche</code>). Source: <code>niches/*.yaml</code></p>
<p class="muted">Open content = how much CC BY, CC BY-SA, CC0 or public-domain material exists (an estimate). Campaigns = how likely paid clipping campaigns are. Sorted by open content.</p>
<div class="tablewrap"><table><thead><tr><th>Niche</th><th>Genres</th><th>Writes in</th><th>Open content</th><th>Campaigns</th></tr></thead><tbody>{niche_rows}</tbody></table></div>
{"".join(niche_card(n, lib) for n in niches)}</section>

<section id="explorer"><h2>Pair explorer</h2>
<p class="muted">Pick a format and a genre to see the edit settings the agent starts from.</p>
<div class="pickers"><label>Format <select id="pf"></select></label><label>Genre <select id="pg"></select></label></div>
<div id="pout" class="card open"></div></section>

<section id="rules"><h2>Platform rules</h2><p class="muted">Applied to every clip. Source: <code>shared/platform_rules.md</code></p>
<div class="prose">{markdown(lib.platform_rules)}</div></section>

<section id="genres"><h2>Genre playbooks</h2><p class="muted">What makes a great moment, and how the clip is packaged. Source: <code>genres/*.yaml</code></p>
{"".join(genre_card(g, lib) for g in genres)}</section>

<section id="formats"><h2>Format playbooks</h2><p class="muted">How each kind of filming is framed and cut. Source: <code>formats/*.yaml</code></p>
{"".join(format_card(f, lib) for f in formats)}</section>

<section id="combos"><h2>Special pairs</h2><p class="muted">Adjustments for particular format + genre pairs. Source: <code>taxonomy.yaml</code> → combos</p>
<div class="tablewrap"><table><thead><tr><th>Format</th><th>Genre</th><th>Layout</th><th>Captions</th><th>Notes</th></tr></thead><tbody>{combos}</tbody></table></div></section>

<section id="captions"><h2>Caption styles</h2><p class="muted">Approximate previews on a 1080×1920 frame. Shaded areas are covered by the app's buttons and text. Fonts show only if installed. Source: <code>shared/caption_styles.yaml</code></p>
<div class="phones">{"".join(phone(sid, s, lib.text_cards) for sid, s in lib.caption_styles.items())}</div></section>

<section id="layouts"><h2>Layouts</h2><p class="muted">Reframing modes the render scripts must support. Source: <code>shared/layouts.yaml</code></p>
<div class="tablewrap"><table><thead><tr><th>Layout</th><th>What it does</th><th>Use when</th><th>Full bleed</th><th>Fallback</th></tr></thead><tbody>{layouts}</tbody></table></div></section>

<section id="settings"><h2>Settings</h2><p class="muted">Every number and limit. Source: <code>taxonomy.yaml</code></p>
<details class="card"><summary><span class="cname">taxonomy.yaml</span><span class="cmeta">limits, classifier, shortlist, credit lines, special pairs</span></summary>
<div class="cbody"><pre class="tpl">{esc((lib.root / "taxonomy.yaml").read_text(encoding="utf-8"))}</pre></div></details></section>

<section id="templates"><h2>Prompt templates</h2><p class="muted">The prompt text for each step. Highlighted <mark>{{{{placeholders}}}}</mark> are filled from the playbooks and the source. Source: <code>templates/</code></p>
{templates}</section>

<section id="example"><h2>Example prompt</h2><p class="muted">One fully composed prompt, exactly as the model receives it.</p>{example}</section>
</main>
<script type="application/json" id="pairs">{pairs_json}</script>
<script>{JS}</script>
</body></html>
"""


CSS = """
:root{--bg:#f6f5f1;--panel:#ffffff;--ink:#1d1c1a;--muted:#6b6963;--line:#e3e1da;--accent:#b4450f;--accent-soft:#fdf0e7;--code:#f0eee8;--ok:#1f7a3f;--bad:#b42318;--mark:#fff3b0}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#141412;--panel:#1c1b19;--ink:#ebe9e3;--muted:#a19f97;--line:#302f2b;--accent:#f39a5c;--accent-soft:#2b1d13;--code:#262522;--ok:#5fcf86;--bad:#ff8a7a;--mark:#5a4a12}}
:root[data-theme="dark"]{--bg:#141412;--panel:#1c1b19;--ink:#ebe9e3;--muted:#a19f97;--line:#302f2b;--accent:#f39a5c;--accent-soft:#2b1d13;--code:#262522;--ok:#5fcf86;--bad:#ff8a7a;--mark:#5a4a12}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:90px}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--accent)}code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.88em;background:var(--code);padding:.08em .35em;border-radius:4px}
pre{background:var(--code);padding:12px 14px;border-radius:8px;overflow:auto;font:12.5px/1.5 ui-monospace,SFMono-Regular,Menlo,monospace;white-space:pre-wrap;word-break:break-word}
pre.small{font-size:12px;margin:.4em 0 0}pre.tpl{max-height:640px}mark{background:var(--mark);color:inherit;border-radius:3px}
.muted{color:var(--muted)}.small{font-size:12px}.ok{color:var(--ok);font-weight:600}.bad{color:var(--bad);font-weight:600}
.top{position:sticky;top:0;z-index:5;display:flex;gap:16px;align-items:center;justify-content:space-between;flex-wrap:wrap;padding:14px 24px;background:var(--panel);border-bottom:1px solid var(--line)}
.top h1{margin:0;font-size:20px}.top p{margin:2px 0 0;font-size:13px}
.tools{display:flex;gap:8px;flex-wrap:wrap}.tools input{min-width:260px;padding:8px 10px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit}
button{padding:8px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;cursor:pointer}button:hover{border-color:var(--accent)}
.side{position:fixed;top:78px;left:0;width:220px;bottom:0;overflow:auto;padding:16px 12px;border-right:1px solid var(--line)}
.side a{display:block;padding:6px 10px;border-radius:6px;color:var(--ink);text-decoration:none;font-size:14px}.side a:hover{background:var(--accent-soft);color:var(--accent)}
main{margin-left:220px;padding:8px 32px 80px;max-width:1180px}
section{padding-top:18px}h2{font-size:22px;margin:.6em 0 .2em}h3{font-size:16px;margin:1.2em 0 .4em}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px;margin:14px 0}
.tile{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px}.tile b{display:block;font-size:24px;color:var(--accent)}.tile span{font-size:13px;color:var(--muted)}
.tablewrap{overflow-x:auto}table{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);border-radius:8px;font-size:14px}
th,td{text-align:left;vertical-align:top;padding:8px 10px;border-bottom:1px solid var(--line)}th{background:var(--code);font-weight:600}td ul{margin:0;padding-left:18px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;margin:10px 0}
.card>summary{list-style:none;cursor:pointer;padding:12px 16px;display:flex;flex-wrap:wrap;gap:4px 14px;align-items:baseline}
.card>summary::-webkit-details-marker{display:none}.card>summary::before{content:"▸";color:var(--muted);margin-right:-6px}.card[open]>summary::before{content:"▾"}
.cname{font-weight:650;font-size:16px}.cmeta{color:var(--muted);font-size:13px}
.cbody{padding:0 16px 16px;border-top:1px solid var(--line)}.lead{font-size:15.5px;margin:12px 0}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:4px 24px}
.field{margin:12px 0}.flabel{font-size:12px;font-weight:650;text-transform:uppercase;letter-spacing:.04em;color:var(--muted);margin-bottom:4px}
.fbody ul{margin:0;padding-left:18px}.fbody li{margin:2px 0}.ex{color:var(--muted);font-style:italic;font-size:13.5px}
.chip{display:inline-block;padding:2px 8px;margin:2px 4px 2px 0;border-radius:999px;background:var(--code);font-size:12.5px}
.chip.card{background:#fff;color:#111;border:1px solid var(--line);border-radius:6px;font-weight:600}.chip.note{background:var(--accent-soft);color:var(--accent)}
.chip.link{text-decoration:none;color:var(--ink)}.chip.link:hover{background:var(--accent-soft);color:var(--accent)}
.lenbar{position:relative;height:12px;background:var(--code);border-radius:6px;margin:6px 0 4px}
.lenrange{position:absolute;top:0;bottom:0;background:color-mix(in srgb,var(--accent) 30%,transparent);border-radius:6px}
.lenideal{position:absolute;top:0;bottom:0;background:var(--accent);border-radius:6px}.lenmark{position:absolute;top:-3px;bottom:-3px;width:2px;background:var(--ink);opacity:.5}
.lenlabel{font-size:13px;color:var(--muted)}
.weights{display:grid;gap:3px}.wrow{display:grid;grid-template-columns:92px 1fr 40px;gap:8px;align-items:center;font-size:13px}
.wbar{height:8px;background:var(--code);border-radius:4px;overflow:hidden}.wbar span{display:block;height:100%;background:var(--accent)}
.prose{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:4px 20px 12px}.prose h3,.prose h4{margin-top:1.2em}
.phones{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:18px}
.phonewrap{margin:0}.phone{position:relative;width:180px;height:320px;border-radius:16px;overflow:hidden;background:linear-gradient(160deg,#5b6b7d,#2b3440 55%,#1b1f24);border:3px solid #111;margin:auto}
.zone{position:absolute;background:repeating-linear-gradient(45deg,rgba(255,255,255,.14) 0 6px,rgba(255,255,255,.05) 6px 12px)}
.ztop{top:0;left:0;right:0;height:42px}.zbottom{bottom:0;left:0;right:0;height:70px}.zright{top:42px;bottom:70px;right:0;width:20px}
.hookcard{position:absolute;left:50%;transform:translateX(-50%);font:800 11px system-ui;padding:3px 7px;border-radius:4px;white-space:nowrap}
.cap{position:absolute;left:0;right:0;text-align:center;font-weight:900;letter-spacing:.01em}
figcaption{font-size:13px;margin-top:8px;text-align:center}
.pickers{display:flex;gap:12px;flex-wrap:wrap;margin:8px 0}.pickers select{padding:7px 8px;border:1px solid var(--line);border-radius:8px;background:var(--panel);color:var(--ink);font:inherit;max-width:100%}
#pout{padding:4px 16px 12px}
.swatch{display:inline-block;width:22px;height:22px;border-radius:6px;margin:0 6px -6px 0;border:1px solid var(--line)}
.lvl{padding:1px 8px;border-radius:999px;font-size:12.5px;background:var(--code)}.lvl-high{background:#dcfce7;color:#14532d}.lvl-medium{background:#fef9c3;color:#713f12}.lvl-low{background:#ffedd5;color:#7c2d12}.lvl-none{background:#fee2e2;color:#7f1d1d}.hidden{display:none!important}
@media (max-width:860px){.side{display:none}main{margin-left:0;padding:8px 16px 60px}.grid2{grid-template-columns:1fr}.tools input{min-width:0;width:100%}.top{padding:12px 16px;position:static}html{scroll-padding-top:12px}}
"""

JS = """
const data = JSON.parse(document.getElementById('pairs').textContent);
const pf = document.getElementById('pf'), pg = document.getElementById('pg'), out = document.getElementById('pout');
for (const [id, name] of Object.entries(data.formats)) pf.add(new Option(name + ' (' + id + ')', id));
for (const [id, name] of Object.entries(data.genres)) pg.add(new Option(name + ' (' + id + ')', id));
pg.value = 'business_money'; pf.value = 'multi_speaker_seated';
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
function show() {
  const d = data.defaults[pf.value][pg.value];
  const trim = d.silence_trim.enabled ? d.silence_trim.level + ' (gaps over ' + d.silence_trim.threshold_ms + ' ms)' : 'off';
  const punch = d.punch_in.enabled ? d.punch_in.level + ' (up to ' + d.punch_in.max_per_clip + ' per clip)' : 'off';
  const w = Object.entries(d.score_weights).map(([k, v]) => k + ' ' + Math.round(v * 100) + '%').join(' · ');
  const rows = [
    ['Default layout', '<code>' + esc(d.layout) + '</code>'],
    ['Allowed layouts', d.allowed_layouts.map(l => '<code>' + esc(l) + '</code>').join(' ')],
    ['Caption style', '<code>' + esc(d.caption_style) + '</code>'],
    ['Silence trim', esc(trim)], ['Punch-in zooms', esc(punch)],
    ['Length', d.length_s.min + '–' + d.length_s.max + ' s, ideal ' + d.length_s.ideal[0] + '–' + d.length_s.ideal[1] + ' s'],
    ['Score weights', esc(w)],
    ['Special notes', d.notes.length ? '<ul>' + d.notes.map(n => '<li>' + esc(n) + '</li>').join('') + '</ul>' : '<span class="muted">none</span>'],
    ['Playbooks', '<a href="#format-' + pf.value + '">format</a> · <a href="#genre-' + pg.value + '">genre</a>'],
  ];
  out.innerHTML = '<table><tbody>' + rows.map(r => '<tr><th>' + r[0] + '</th><td>' + r[1] + '</td></tr>').join('') + '</tbody></table>';
}
pf.onchange = pg.onchange = show; show();
const q = document.getElementById('q');
q.oninput = () => {
  const term = q.value.trim().toLowerCase();
  document.querySelectorAll('details.card').forEach(c => {
    const hit = !term || c.textContent.toLowerCase().includes(term);
    c.classList.toggle('hidden', !hit);
    if (term && hit) c.open = true;
  });
};
const btn = document.getElementById('expand');
btn.onclick = () => {
  const open = btn.textContent === 'Expand all';
  document.querySelectorAll('details.card').forEach(c => c.open = open);
  btn.textContent = open ? 'Collapse all' : 'Expand all';
};
document.querySelectorAll('a[href^="#genre-"],a[href^="#format-"],a[href^="#niche-"],a[href^="#style-"]').forEach(a => a.addEventListener('click', () => {
  const t = document.querySelector(a.getAttribute('href')); if (t) t.open = true;
}));
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m clipper.playbook_view", description="Render the prompt library as a local HTML page.")
    parser.add_argument("--out", default=str(DEFAULT_OUT), help="where to write the page")
    args = parser.parse_args(argv)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(render(pl.load_library()), encoding="utf-8")
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
