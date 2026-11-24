"""The judge: Claude scores every candidate clip from the local model and keeps the best few.

Stage between the shortlist (Llama, 10 or more candidates) and the final pick
(Claude writes the edit and the story layer for the winners only)::

    shortlist -> merge_candidates -> [screen] -> judge -> final_pick -> render

The rubric, gates, genre lenses and platform notes live in
``clipper/prompts/judge/``. The criteria follow seven content lines the owner
chose (share potential, pain-point hooks, hook-story-payoff, proof, saves,
making it ours, a genuine question to comment on), checked against
``reports/Viral Shorts and Reels by niche.md`` and ``reports/Shorts and Reels
clip ranking.md``. Claude scores the criteria and writes the evidence fields;
this module computes the length fit, applies the gates per platform, weights
the scores for the genre (each lens may shift the weights with ``emphasis``),
turns them into a YouTube and an Instagram total out of 100, routes each kept
clip to both platforms or one, and checks the answer.

    uv run python -m clipper.judge validate
    uv run python -m clipper.judge compose --input input.json --format F --genre G [--niche N]
    uv run python -m clipper.judge check --input input.json --answer answer.json --genre G

This module makes no AI calls. It only builds text and checks JSON.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from clipper import prompt_library as pl

ROOT = pl.ROOT / "judge"
PLATFORMS = ("youtube", "instagram")
VERDICTS = ("keep", "reject")
JUDGED = "length_fit"  # the one weighted criterion the pipeline computes itself
ADDED_VALUE_MAX = 8
QUOTED = ("first_line", "payoff_line")  # evidence copied word for word from the transcript
LENS_LISTS = ("prefer", "reject", "hooks", "pain_points", "proof", "comment_questions")


@dataclass
class Judge:
    rubric: dict[str, Any]
    lenses: dict[str, dict[str, Any]]
    platforms: str
    problems: list[str] = field(default_factory=list)

    @property
    def score_keys(self) -> list[str]:
        return list(self.rubric["criteria"])

    @property
    def evidence_keys(self) -> list[str]:
        return list(self.rubric["evidence_fields"])

    def lens(self, genre_id: str | None) -> dict[str, Any]:
        return self.lenses.get(genre_id or "") or self.lenses["default"]


def load_judge(root: Path | str = ROOT) -> Judge:
    root = Path(root)
    problems: list[str] = []
    try:
        rubric = yaml.safe_load((root / "rubric.yaml").read_text(encoding="utf-8")) or {}
        lenses = yaml.safe_load((root / "lenses.yaml").read_text(encoding="utf-8")) or {}
        platforms = (root / "platforms.md").read_text(encoding="utf-8").strip()
    except (OSError, yaml.YAMLError) as exc:
        return Judge({}, {}, "", [f"judge library cannot be read: {exc}"])
    return Judge(rubric, lenses, platforms, problems)


def validate_judge(lib: pl.Library, judge: Judge) -> list[str]:
    """Problems in the judge library. Empty means consistent."""
    problems = list(judge.problems)
    if problems:
        return problems
    rubric = judge.rubric
    keys = set(judge.score_keys)
    for key, crit in rubric["criteria"].items():
        for part in ("line", "name", "question", "anchors", "evidence"):
            if part not in crit:
                problems.append(f"criterion {key}: missing {part}")
    missing_quoted = [k for k in QUOTED if k not in rubric.get("evidence_fields", {})]
    if missing_quoted:
        problems.append(f"evidence_fields must include {missing_quoted}")
    for platform in PLATFORMS:
        weights = rubric["weights"].get(platform, {})
        if set(weights) != keys | {JUDGED}:
            problems.append(f"weights.{platform} must cover exactly {sorted(keys | {JUDGED})}")
        if abs(sum(weights.values()) - 100) > 0.01:
            problems.append(f"weights.{platform} add up to {sum(weights.values())}, not 100")
        bands = rubric["length_fit"].get(platform, [])
        if not bands or bands[0][0] != 0 or any(a[1] != b[0] for a, b in itertools.pairwise(bands)):
            problems.append(f"length_fit.{platform} must start at 0 and have no gaps")
    for gid, gate in rubric["gates"].items():
        if gate.get("applies") not in (*PLATFORMS, "both"):
            problems.append(f"gate {gid}: applies must be youtube, instagram or both")
        if not gate.get("rule"):
            problems.append(f"gate {gid}: missing rule")
    for name in ("default", *lib.genres):
        lens = judge.lenses.get(name)
        if lens is None and name != "default":
            continue
        if lens is None:
            problems.append("lenses.yaml needs a default lens")
            continue
        for part in ("evidence", "in_point", "out_point", "prefer", "reject"):
            if part not in lens:
                problems.append(f"lens {name}: missing {part}")
        for part in LENS_LISTS:
            if part in lens and not isinstance(lens[part], list):
                problems.append(f"lens {name}: {part} must be a list")
        for platform, band in (lens.get("length") or {}).items():
            ok = platform in PLATFORMS and isinstance(band, list) and len(band) == 2 and 0 < band[0] < band[1]
            if not ok:
                problems.append(f"lens {name}: length.{platform} must be [shortest, longest] seconds for youtube or instagram")
        for key, factor in (lens.get("emphasis") or {}).items():
            if key not in keys:
                problems.append(f"lens {name}: emphasis on unknown criterion {key}")
            elif not isinstance(factor, int | float) or not 0 <= factor <= 3:
                problems.append(f"lens {name}: emphasis {key} must be a number from 0 to 3")
    for name in judge.lenses:
        if name != "default" and name not in lib.genres:
            problems.append(f"lens {name}: no such genre")
    missing = [g for g in lib.genres if g not in judge.lenses]
    if missing:
        problems.append(f"genres without a judge lens (they use the default): {missing}")
    for template in ("judge.system", "judge.user"):
        if template not in lib.templates:
            problems.append(f"template {template}.md is missing")
    return problems


# --------------------------------------------------------------------------
# Composing the judge prompt
# --------------------------------------------------------------------------


LENGTH_NEAR_S = 10  # within this many seconds of a lens's band scores LENGTH_SCORES[1]
LENGTH_SCORES = (10, 7, 4)  # inside the band, near it, beyond it


def length_fit(judge: Judge, platform: str, seconds: float, genre_id: str | None = None) -> int:
    """0-10 for the clip's length: the genre lens's band when it has one, else the rubric's curve."""
    band = (judge.lens(genre_id).get("length") or {}).get(platform)
    if band:
        low, high = band
        if low <= seconds <= high:
            return LENGTH_SCORES[0]
        return LENGTH_SCORES[1] if low - LENGTH_NEAR_S <= seconds <= high + LENGTH_NEAR_S else LENGTH_SCORES[2]
    for low, high, score in judge.rubric["length_fit"][platform]:
        if low <= seconds < high:
            return int(score)
    return 0


def weights_for(judge: Judge, platform: str, genre_id: str | None = None) -> dict[str, float]:
    """The platform's weights, shifted by the genre lens's ``emphasis`` and rescaled to add up to 100."""
    base = judge.rubric["weights"][platform]
    emphasis = judge.lens(genre_id).get("emphasis") or {}
    raw = {key: value * float(emphasis.get(key, 1.0)) for key, value in base.items()}
    total = sum(raw.values()) or 1.0
    return {key: round(value * 100 / total, 2) for key, value in raw.items()}


def _criteria_block(judge: Judge) -> str:
    out = []
    for key, crit in judge.rubric["criteria"].items():
        anchors = "; ".join(f"{band}: {text}" for band, text in crit["anchors"].items())
        out.append(
            f"- **`{key}`, {crit['name']}** (line {crit['line']}). {crit['question']} Anchors: {anchors} Evidence: {crit['evidence']}"
        )
    return "\n".join(out)


def _weights_block(judge: Judge, genre_id: str | None = None) -> str:
    rows = []
    for platform in PLATFORMS:
        weights = weights_for(judge, platform, genre_id)
        rows.append(f"- {platform}: " + ", ".join(f"{key} {value:.1f}" for key, value in weights.items()))
    return "\n".join(rows)


def _evidence_block(judge: Judge) -> str:
    return "\n".join(f"- `{key}`: {text}" for key, text in judge.rubric["evidence_fields"].items())


def _lens_extras(lens: dict[str, Any]) -> str:
    """The genre's audience notes for lines 2, 4, 5 and 7, when the lens has them."""
    rows = []
    if lens.get("hooks"):
        rows.append("- Hooks that work here: " + "; ".join(lens["hooks"]))
    if lens.get("pain_points"):
        rows.append("- What this audience worries about or wonders (line 2; inferred, not surveyed): " + "; ".join(lens["pain_points"]))
    if lens.get("proof"):
        rows.append("- Proof this audience trusts (line 4): " + "; ".join(lens["proof"]))
    if lens.get("saves"):
        rows.append(f"- What gets saved (line 5): {lens['saves']}")
    if lens.get("comment_questions"):
        rows.append("- Questions that earn genuine replies (line 7): " + "; ".join(lens["comment_questions"]))
    if lens.get("length"):
        bands = ", ".join(f"{p} {a}-{b} s" for p, (a, b) in lens["length"].items())
        rows.append(f"- Length that scores 10 for length_fit: {bands} (within {LENGTH_NEAR_S} s of it scores 7, beyond 4)")
    if lens.get("emphasis"):
        rows.append("- Weight shifts for this genre: " + ", ".join(f"{k} x{v:g}" for k, v in lens["emphasis"].items()))
    return "\n".join(rows)


def _gates_block(judge: Judge) -> str:
    where = {"both": "both platforms", "youtube": "YouTube only", "instagram": "Instagram only"}
    return "\n".join(f"- `{gid}` ({where[g['applies']]}): {g['rule']}" for gid, g in judge.rubric["gates"].items())


def _niche_line(lib: pl.Library, niche_id: str | None) -> str:
    if not niche_id:
        return ""
    niche = lib.niches[niche_id]
    markets = ", ".join(niche.get("markets", []))
    line = f"Account niche: {niche['name']}. Audience: {niche.get('audience', '')} Markets: {markets}.\n"
    bar = pl.owner_bar(lib, niche_id)
    if bar:  # the judge scores a clip that misses the owner's saved Reels low on hook, emotion and shareability
        line += "\n## The bar: what the owner saves in this niche\n" + bar
    return line


def build_judge(
    lib: pl.Library,
    judge: Judge,
    format_id: str,
    genre_id: str,
    source: dict[str, Any],
    lines: list[dict[str, Any]],
    candidates: list[dict[str, Any]],
    *,
    niche_id: str | None = None,
    keep: int | None = None,
    sight_frames: int = 0,
) -> pl.Prompt:
    """Compose the judge prompt. Refuses sources whose rights are not approved.

    With ``sight_frames`` the prompt tells Claude a contact sheet of that many
    frames comes with each candidate (Eyes' sight, see clipper/eyes.py).
    """
    status = source.get("rights_status")
    if status is not None and status != "approved":
        raise PermissionError(f"rights_status is '{status}': only approved sources may be processed")
    if not candidates:
        raise ValueError("there are no candidates to judge")
    gen = pl._need(lib.genres, genre_id, "genre")
    pl._need(lib.formats, format_id, "format")
    rubric = judge.rubric
    keep = max(1, min(keep or rubric["keep"], rubric["keep"]))
    lens = judge.lens(genre_id)
    low, high = gen["length_s"]["ideal"]
    system = pl.render(
        lib.templates["judge.system"],
        {
            "candidate_count": len(candidates),
            "keep": keep,
            "platform_block": judge.platforms,
            "genre_name": gen["name"],
            "genre_summary": gen["summary"],
            "audience_intent": gen["audience_intent"],
            "ideal_low": low,
            "ideal_high": high,
            "genre_max": gen["length_s"]["max"],
            "niche_block": _niche_line(lib, niche_id),
            "lens_evidence": lens["evidence"],
            "lens_in_point": lens["in_point"],
            "lens_out_point": lens["out_point"],
            "lens_prefer": "; ".join(lens["prefer"]),
            "lens_reject": "; ".join(lens["reject"]),
            "lens_extras": _lens_extras(lens),
            "eyes_block": pl.render(lib.templates["eyes.judge"], {"frames": sight_frames}) + "\n\n" if sight_frames else "",
            "max_beats": lib.transformations["story"]["max_beats"],
            "gates_block": _gates_block(judge),
            "criteria_block": _criteria_block(judge),
            "weights_block": _weights_block(judge, genre_id),
            "evidence_block": _evidence_block(judge),
            "min_clip_s": rubric["min_clip_s"],
            "min_total": rubric["min_total"],
            "failure_block": pl._bullets([f"`{k}`: {v}" for k, v in rubric["failure_codes"].items()]),
            "gate_ids": ", ".join(f"`{g}`" for g in rubric["gates"]),
            "score_keys": ", ".join(f"`{k}`" for k in judge.score_keys),
            "failure_ids": ", ".join(f"`{k}`" for k in rubric["failure_codes"]),
        },
    )
    user = pl.render(
        lib.templates["judge.user"],
        {
            "title": pl._clean(source.get("title"), 200) or "unknown",
            "creator": pl._clean(source.get("creator") or source.get("channel"), 100) or "unknown",
            "duration": pl.format_duration(source.get("duration_seconds")),
            "language": pl._clean(source.get("language"), 40) or "unknown",
            "rights_line": pl.rights_line(source),
            "description": pl._clean(source.get("description"), 600) or "none",
            "format_id": format_id,
            "genre_id": genre_id,
            "candidate_count": len(candidates),
            "candidate_blocks": pl._candidate_blocks(lines, candidates),
        },
    )
    schema = schema_judge(judge, [c["id"] for c in candidates], keep)
    meta = {"tokens": pl.estimate_tokens(system) + pl.estimate_tokens(user), "keep": keep, "genre": genre_id, "format": format_id}
    return pl.Prompt("judge", system, user, schema, meta)


def schema_judge(judge: Judge, candidate_ids: list[str], keep: int) -> dict[str, Any]:
    rubric = judge.rubric
    score = {"type": "integer", "minimum": 0, "maximum": 10}
    text = {"type": "string", "minLength": 1}
    entry = pl._enum_schema(
        {
            "candidate_id": {"enum": candidate_ids},
            "start_line": {"type": "integer"},
            "end_line": {"type": "integer"},
            **{key: text for key in judge.evidence_keys},
            "claim_risk": {"type": "boolean"},
            "gates": {"type": "array", "items": {"enum": list(rubric["gates"])}, "uniqueItems": True},
            "scores": pl._enum_schema({key: score for key in judge.score_keys}),
            "verdict": {"enum": list(VERDICTS)},
            "failure": {"anyOf": [{"enum": list(rubric["failure_codes"])}, {"type": "null"}]},
            "reason": text,
        }
    )
    return pl._enum_schema(
        {
            "candidates": {"type": "array", "items": entry, "minItems": len(candidate_ids), "maxItems": len(candidate_ids)},
            "ranking": {"type": "array", "items": {"enum": candidate_ids}, "maxItems": keep, "uniqueItems": True},
            "comparison": {"type": "string"},
            "notes": {"type": "string"},
        }
    )


# --------------------------------------------------------------------------
# Checking the answer and choosing the winners
# --------------------------------------------------------------------------


def _seconds(by_n: dict[int, dict[str, Any]], start: int, end: int) -> float:
    return by_n[end]["end"] - by_n[start]["start"]


def platform_totals(judge: Judge, scores: dict[str, int], seconds: float, genre_id: str | None = None) -> dict[str, float]:
    """Weighted totals out of 100 for each platform, with the computed length fit and the genre's emphasis."""
    totals = {}
    for platform in PLATFORMS:
        weights = weights_for(judge, platform, genre_id)
        full = {
            **scores,
            "added_value": min(scores["added_value"], ADDED_VALUE_MAX),
            JUDGED: length_fit(judge, platform, seconds, genre_id),
        }
        totals[platform] = round(sum(weights[key] * full[key] / 10 for key in weights), 1)
    return totals


def check_judge(
    lib: pl.Library,
    judge: Judge,
    answer: Any,
    lines: list[dict[str, Any]],
    candidates: list[dict[str, Any]],
    keep: int,
    genre_id: str | None = None,
) -> dict[str, Any]:
    """Validate the judge's answer and choose the winners.

    Returns ``{"errors", "warnings", "cards", "winners"}``. ``cards`` holds one
    scorecard per candidate (scores, gates per platform, totals, route);
    ``winners`` the kept candidates in rank order, each a copy of the
    candidate with the judge's lines and a ``judge`` scorecard. Errors mean the
    answer must be repaired.
    """
    rubric = judge.rubric
    schema = schema_judge(judge, [c["id"] for c in candidates], keep)
    errors = [e.split(": ", 1)[1] for e in pl._schema_problems(schema, answer, "answer")]
    warnings: list[str] = []
    if errors:
        return {"errors": errors, "warnings": warnings, "cards": {}, "winners": []}

    by_n = {line["n"]: line for line in lines}
    by_id = {c["id"]: c for c in candidates}
    cards: dict[str, dict[str, Any]] = {}
    seen: set[str] = set()
    for item in answer["candidates"]:
        cid = item["candidate_id"]
        tag = f"candidate {cid}"
        if cid in seen:
            errors.append(f"{tag} is judged twice")
            continue
        seen.add(cid)
        cand = by_id[cid]
        ctx = range(cand.get("ctx_start", cand["start_line"]), cand.get("ctx_end", cand["end_line"]) + 1)
        start, end = item["start_line"], item["end_line"]
        if start not in ctx or end not in ctx or start not in by_n or end not in by_n or start > end:
            errors.append(f"{tag}: start_line and end_line must be lines shown for it ({ctx.start}-{ctx.stop - 1}), start first")
            continue
        clip_tokens = [tok for n in range(start, end + 1) if n in by_n for tok in pl.tokens(by_n[n]["text"])]
        for key in QUOTED:
            if pl._find_run(clip_tokens, pl.tokens(item[key])) < 0:
                errors.append(f"{tag}: {key} must be copied exactly from lines {start}-{end}")
        if item["verdict"] == "reject" and not item["failure"]:
            errors.append(f"{tag}: a rejected candidate needs a failure code")
        if item["scores"]["added_value"] > ADDED_VALUE_MAX:
            warnings.append(f"{tag}: added_value capped at {ADDED_VALUE_MAX} (no voiceover in this pipeline)")
        seconds = _seconds(by_n, start, end)
        gates = list(item["gates"])
        if item["claim_risk"] and seconds > 60 and "claim_over_60" not in gates:
            gates.append("claim_over_60")
        if seconds >= 180 and "too_long_for_reels" not in gates:
            gates.append("too_long_for_reels")
        if seconds < rubric["min_clip_s"] and "too_short" not in gates:
            gates.append("too_short")
        blocked = set()
        for gid in gates:
            applies = rubric["gates"][gid]["applies"]
            blocked |= set(PLATFORMS) if applies == "both" else {applies}
        totals = platform_totals(judge, item["scores"], seconds, genre_id)
        open_platforms = [p for p in PLATFORMS if p not in blocked]
        best = max((totals[p] for p in open_platforms), default=0.0)
        route: list[str] = []
        if open_platforms:
            top = max(open_platforms, key=lambda p: totals[p])
            route = [p for p in open_platforms if totals[top] - totals[p] <= rubric["route_margin"]]
        cards[cid] = {
            **{k: item[k] for k in (*judge.evidence_keys, "claim_risk", "verdict", "failure", "reason")},
            "start_line": start,
            "end_line": end,
            "seconds": round(seconds, 1),
            "scores": dict(item["scores"]),
            "gates": gates,
            "blocked": sorted(blocked),
            "totals": totals,
            "best_total": best,
            "route": route,
        }
    missing = sorted(set(by_id) - seen)
    if missing:
        errors.append(f"no judgement for candidates {missing}; judge every candidate")
    if errors:
        return {"errors": errors, "warnings": warnings, "cards": cards, "winners": []}

    winners: list[dict[str, Any]] = []
    taken: set[int] = set()
    for rank, cid in enumerate(answer["ranking"], 1):
        card = cards[cid]
        if card["verdict"] != "keep":
            errors.append(f"ranking lists {cid}, which is judged 'reject'")
            continue
        if not card["route"]:
            warnings.append(f"{cid} dropped: blocked on both platforms by {card['gates']}")
            continue
        if card["best_total"] < rubric["min_total"]:
            warnings.append(f"{cid} dropped: its best total is {card['best_total']}, under the bar of {rubric['min_total']}")
            continue
        span = set(range(card["start_line"], card["end_line"] + 1))
        if len(span & taken) > len(span) / 2:
            warnings.append(f"{cid} dropped: it shares more than half its lines with a higher-ranked clip")
            continue
        taken |= span
        cand = by_id[cid]
        winners.append(
            {
                **cand,
                "start_line": card["start_line"],
                "end_line": card["end_line"],
                "ctx_start": min(cand.get("ctx_start", cand["start_line"]), card["start_line"]),
                "ctx_end": max(cand.get("ctx_end", cand["end_line"]), card["end_line"]),
                "judge": {"rank": len(winners) + 1, **card},
            }
        )
    kept_not_ranked = [cid for cid, card in cards.items() if card["verdict"] == "keep" and cid not in answer["ranking"]]
    if kept_not_ranked and len(answer["ranking"]) < keep:
        warnings.append(f"judged 'keep' but not ranked: {kept_not_ranked}")
    order = [w["id"] for w in winners]
    for a, b in itertools.pairwise(order):
        if cards[b]["best_total"] - cards[a]["best_total"] > 10:
            warnings.append(f"{a} is ranked above {b} although {b} totals {cards[b]['best_total']} against {cards[a]['best_total']}")
    if answer["notes"]:
        warnings.append(f"judge notes: {answer['notes']}")
    return {"errors": errors, "warnings": warnings, "cards": cards, "winners": winners}


def judge_note(winner: dict[str, Any], count: int) -> str:
    """One line for the final-pick prompt: what the judge decided about this candidate."""
    card = winner["judge"]
    route = " and ".join(card["route"])
    note = (
        f"rank {card['rank']} of {count}; YouTube {card['totals']['youtube']}, Instagram {card['totals']['instagram']}; "
        f"post to {route}. Best lines {card['start_line']}-{card['end_line']}. Recipient: {card['recipient']} "
        f"Story layer to add: {card['added_value_plan']}"
    )
    extras = {
        "Pain point for the hook card": card.get("pain_point"),
        "Proof to show": card.get("proof"),
        "Worth saving for": card.get("save_reason"),
        "Question for the caption": card.get("comment_question"),
    }
    useful = [f"{label}: {text}" for label, text in extras.items() if text and text.strip().lower() not in ("-", "none")]
    return note + ("" if not useful else " " + " ".join(f"{u.rstrip('.')}." for u in useful))


def for_final_pick(winners: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The winners as candidates for the final pick, with the judge's note on each."""
    return [{**w, "judge_note": judge_note(w, len(winners))} for w in winners]


# --------------------------------------------------------------------------
# Command line
# --------------------------------------------------------------------------


def _input(path: str, lib: pl.Library) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]]]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    lines = data.get("lines") or pl.lines_from_segments(lib, data.get("segments", []))
    return data.get("source", {}), lines, data.get("candidates", [])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m clipper.judge", description=__doc__.split("\n\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate", help="check the judge library")
    compose = sub.add_parser("compose", help="print the judge prompt")
    check = sub.add_parser("check", help="check a judge answer and show the scorecards")
    for cmd in (compose, check):
        cmd.add_argument("--input", required=True, help="JSON with source, lines (or segments) and candidates")
        cmd.add_argument("--genre", required=True)
    compose.add_argument("--format", required=True)
    compose.add_argument("--niche")
    compose.add_argument("--system-only", action="store_true")
    check.add_argument("--answer", required=True)
    args = parser.parse_args(argv)
    lib, judge = pl.load_library(), load_judge()

    if args.command == "validate":
        problems = validate_judge(lib, judge)
        for problem in problems:
            print(f"PROBLEM  {problem}")
        print(f"{len(judge.score_keys)} criteria, {len(judge.rubric.get('gates', {}))} gates, {len(judge.lenses)} lenses: "
              + ("OK" if not problems else f"{len(problems)} problem(s)"))  # fmt: skip
        return 1 if problems else 0
    source, lines, candidates = _input(args.input, lib)
    if args.command == "compose":
        prompt = build_judge(lib, judge, args.format, args.genre, source, lines, candidates, niche_id=args.niche)
        print(prompt.system if args.system_only else prompt.as_text())
        print(f"\n[about {prompt.meta['tokens']} tokens]", file=sys.stderr)
        return 0
    answer = pl.parse_json(Path(args.answer).read_text(encoding="utf-8"))
    result = check_judge(lib, judge, answer, lines, candidates, judge.rubric["keep"], args.genre)
    for cid, card in result["cards"].items():
        print(f"{cid}  {card['verdict']:<6} YT {card['totals']['youtube']:>5}  IG {card['totals']['instagram']:>5}  "
              f"route {','.join(card['route']) or '-':<17} {card['seconds']:>5} s  gates {card['gates'] or '-'}")  # fmt: skip
    print("winners:", [w["id"] for w in result["winners"]])
    for line in result["errors"]:
        print(f"ERROR    {line}")
    for line in result["warnings"]:
        print(f"WARNING  {line}")
    return 1 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
