"""Clip one video from a link, for a niche, in one command. For the owner's hands-on tests.

    uv run python -m clipper.clip "https://www.youtube.com/watch?v=VIDEO_ID"      # Claude picks the niche

    uv run python -m clipper.clip "https://www.youtube.com/watch?v=VIDEO_ID" --niche comedy_entertainment

    uv run python -m clipper.clip LINK --niche "vintage cars and restoration for US car fans"

    uv run python -m clipper.clip LINK --niche music_live \\
        --campaign "Artist X live clips" --campaign-rules brief.txt

What happens, all for this niche:
  1. With no --niche (or --niche auto), Claude picks the niche and the mode
     from the video's title, channel, description and tags. A niche id from
     the library is used as it is. Anything else is read as a
     description: Claude drafts a niche profile from it (one call) and it is
     saved to clipper/prompts/niches/ for next time.
  2. A YouTube link is resolved to stream and captions links with yt-dlp
     (nothing is downloaded); a direct video link needs --captions.
  3. The local model reads the whole transcript twice, from two angles (the
     genre playbook, then the niche lens's hooks, sends and saves), and
     proposes a first set of 10 to 15 candidate clips; moments both passes
     found rank higher.
  4. Claude screens a big pool, then judges every candidate on the seven-line
     rubric with the niche's lens and keeps the best, up to 5.
  5. Claude writes each winner's edit (hook card from the pain point, proof,
     story beats, motion, captions, title, caption ending on a genuine
     question, plus alternate hook cards and questions for re-posts), checked
     and repaired once, then ffmpeg renders it.

Running this command is the owner's confirmation that the video may be
clipped (DECISIONS.md): the run records that as its rights proof, with the
licence set to campaign, unless --proof and --licence say otherwise. No agent
may run this command. Every clip is pending until you approve it; nothing is
posted.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path
from typing import Any

from clipper import drops, pipeline, render, streams
from clipper import prompt_library as pl

LICENCES = ("campaign", "cc-by", "cc-by-sa", "cc0", "public-domain")


def owner_confirmation(today: dt.date | None = None) -> str:
    """The rights proof recorded when the owner adds a link by hand (DECISIONS.md, Eyes control page)."""
    return f"Added by the owner on {(today or dt.date.today()).isoformat()}, who confirms the right to clip this video."


def video_facts(args: argparse.Namespace) -> dict[str, Any]:
    """What is known about the video before clipping: from YouTube (one lookup, reused later) or from the arguments."""
    facts = {"title": args.title or "", "channel": args.creator or "", "description": args.description or "", "tags": []}
    if streams.is_youtube_url(args.link):
        links = streams.resolve_youtube(args.link, streams=False, need_captions=False)
        facts.update(
            title=facts["title"] or links.title, channel=facts["channel"] or links.channel, duration=links.duration,
            description=facts["description"] or links.description, tags=links.tags,
        )  # fmt: skip
    return facts


def pick_niche(args: argparse.Namespace, log: list[dict[str, Any]]) -> tuple[str, str, str]:
    """Claude picks the niche and the mode from the video's title, channel, description and tags."""
    lib = pl.load_library()
    facts = video_facts(args)
    if not (facts["title"] or facts["description"]):
        raise pipeline.PipelineError("cannot pick a niche without the video's title: pass --title or --niche")
    answer = pl.check_pick_niche(lib, pl.parse_json(pipeline.ask_claude(pl.build_pick_niche(lib, facts), None, log)))
    if answer is None:
        raise pipeline.PipelineError("Claude did not name a niche from the library; pick one by hand")
    niche_id, mode, why = answer
    return niche_id, mode, f"picked by Claude: {why}" if why else "picked by Claude"


def resolve_niche(text: str, log: list[dict[str, Any]]) -> tuple[str, str]:
    """A niche id from the library, or a new profile drafted by Claude from a description. Returns (id, how)."""
    lib = pl.load_library()
    key = text.strip()
    if key in lib.niches:
        return key, "from the library"
    prompt = pl.build_niche_draft(lib, key)
    answer = pl.parse_json(pipeline.ask_claude(prompt, None, log))
    niche, problems = pl.check_niche_draft(lib, answer)
    if niche is None and isinstance(answer, dict) and answer.get("id") in lib.niches:
        return answer["id"], "an existing niche matched the description"
    if niche is None:
        answer = pl.parse_json(pipeline.ask_claude(prompt, prompt.user + "\n\n" + pl.build_repair(lib, problems, json.dumps(answer)), log))
        niche, problems = pl.check_niche_draft(lib, answer)
    if niche is None:
        raise pipeline.PipelineError("Claude's niche draft still fails the check:\n" + "\n".join(problems))
    if niche["id"] in lib.niches:
        return niche["id"], "an existing niche matched the description"
    path = pl.save_niche(lib, niche)
    return niche["id"], f"drafted by Claude and saved to {path.relative_to(pl.ROOT.parent.parent)}"


def read_rules(value: str | None) -> str | None:
    if not value:
        return None
    path = Path(value)
    return path.read_text(encoding="utf-8") if path.exists() else value


def run(args: argparse.Namespace) -> dict[str, Any]:
    log: list[dict[str, Any]] = []
    started = time.time()
    if (args.niche or "auto").strip().lower() == "auto":
        niche_id, picked_mode, niche_how = pick_niche(args, log)
        pipeline.say(f"niche: {niche_id} ({niche_how})")
    else:
        niche_id, niche_how = resolve_niche(args.niche, log)
        picked_mode = "drops" if niche_id in pl.MUSIC_LED_NICHES else "moments"
    if getattr(args, "mode", "auto") in (None, "auto"):
        args.mode = picked_mode
    source = {
        "title": args.title or "",
        "creator": args.creator or "",
        "url": args.link,
        "description": args.description,
        "license_type": args.licence,
        "rights_status": "approved",
        "rights_proof": (args.proof or "").strip() or owner_confirmation(),
    }
    campaign = {"name": args.campaign or "campaign", "rules": read_rules(args.campaign_rules)} if args.campaign_rules else None
    if getattr(args, "mode", "moments") == "drops":
        return run_drops(args, source, niche_id, niche_how, started)
    if streams.is_youtube_url(args.link) and not args.captions:
        links = streams.resolve_youtube(args.link, min_height=args.min_height)
        source["title"] = source["title"] or links.title
        source["creator"] = source["creator"] or links.channel
        out_dir = (
            Path(args.out) if args.out else render.OUT_ROOT / f"{render.slug(source['title'] or 'video')}-{streams.video_id(args.link)}"
        )
        summary = pipeline.clip_from_link(
            links.video, source, links.captions, out_dir, niche_id, args.layout,
            audio_url=links.audio, links_via="youtube", campaign=campaign,
        )  # fmt: skip
    else:
        if not args.captions:
            raise ValueError("a direct video link needs --captions (an SRT or WebVTT link or file)")
        if not source["title"]:
            raise ValueError("a direct video link needs --title")
        out_dir = Path(args.out) if args.out else render.OUT_ROOT / render.slug(source["title"])
        summary = pipeline.clip_from_link(args.link, source, args.captions, out_dir, niche_id, args.layout, campaign=campaign)
    summary["niche_how"] = niche_how
    summary["total_seconds"] = round(time.time() - started, 1)
    return {"out_dir": out_dir, "summary": summary, "niche": niche_id}


def run_drops(args: argparse.Namespace, source: dict[str, Any], niche_id: str, niche_how: str, started: float) -> dict[str, Any]:
    """Music drops: listen and look for the drops, cut them with no text (clipper/drops.py). No AI calls."""
    audio = None
    if streams.is_youtube_url(args.link):
        links = streams.resolve_youtube(args.link, min_height=args.min_height, need_captions=False)
        video, audio = links.video, links.audio
        source["title"] = source["title"] or links.title
        source["creator"] = source["creator"] or links.channel
        name = f"{render.slug(source['title'] or 'set')}-{streams.video_id(args.link)}-drops"
    else:
        video = args.link
        name = f"{render.slug(source['title'] or 'set')}-drops"
    out_dir = Path(args.out) if args.out else render.OUT_ROOT / name
    summary = drops.run(video, audio, source, out_dir, niche_id, count=args.count, say=pipeline.say)
    summary["niche_how"] = niche_how
    summary["total_seconds"] = round(time.time() - started, 1)
    return {"out_dir": out_dir, "summary": summary, "niche": niche_id}


def report(result: dict[str, Any]) -> None:
    summary, out_dir = result["summary"], result["out_dir"]
    c = summary["classification"]
    judge = summary.get("judge") or {}
    print(f"niche: {result['niche']} ({summary.get('niche_how')})")
    print(f"classified: {c['format']} ({c['format_confidence']}), {c['genre']} ({c['genre_confidence']})")
    for note in summary.get("shortlist_notes", []):
        print(f"  {note}")
    print(f"first set: {len(summary.get('first_set') or [])} candidates; judged: {len(judge.get('cards') or {})}; "
          f"kept: {len(judge.get('kept') or [])}; clips rendered: {len(summary['clips'])}; {summary['total_seconds']} s")  # fmt: skip
    if judge.get("comparison"):
        print(f"judge's ranking: {judge['comparison']}")
    for clip in summary["clips"]:
        folder = out_dir / clip["folder"]
        post = json.loads((folder / "post.json").read_text(encoding="utf-8")) if (folder / "post.json").exists() else {}
        edit = json.loads((folder / "edit.json").read_text(encoding="utf-8")) if (folder / "edit.json").exists() else {}
        totals = clip.get("totals") or {}
        print(f"\n{clip['folder']}: rank {clip.get('rank')}, YouTube {totals.get('youtube')}, Instagram {totals.get('instagram')}, "
              f"post to {' and '.join(clip.get('route') or [])}, {clip['output']['duration_s']:.1f} s")  # fmt: skip
        print(f"  hook card: {(edit.get('clip') or {}).get('hook_card')}")
        print(f"  title: {(post.get('youtube') or {}).get('title')}")
        alts = post.get("alternates") or {}
        if alts.get("hook_cards"):
            print(f"  other hook cards: {' | '.join(alts['hook_cards'])}")
        if alts.get("questions"):
            print(f"  other questions: {' | '.join(alts['questions'])}")
        if clip.get("problems"):
            print(f"  problems: {clip['problems']}")
    print(f"\nclips in {out_dir} (pending your approval; the source video was not saved)")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m clipper.clip", description=__doc__.split("\n\n")[0])
    parser.add_argument("link", help="a YouTube page link, or a direct video link (then also --captions and --title)")
    parser.add_argument("--niche", default="auto",
                        help="auto (default: Claude picks it from the title, channel and description), a niche id "
                        "(see clipper/prompts/niches/), or a description of a new niche")  # fmt: skip
    parser.add_argument("--proof", help="optional: where the right to clip comes from (default: your confirmation, with today's date)")
    parser.add_argument("--licence", "--license", dest="licence", default="campaign", choices=LICENCES, help="optional (default: campaign)")
    parser.add_argument("--campaign", help="the campaign's name")
    parser.add_argument("--campaign-rules", help="the campaign's brief: a text file, or the text itself")
    parser.add_argument("--captions", help="captions link or file (needed for a direct video link)")
    parser.add_argument("--title", help="the video's title (taken from YouTube when empty)")
    parser.add_argument("--creator", help="the channel or creator (taken from YouTube when empty)")
    parser.add_argument("--description", default="")
    parser.add_argument("--layout", choices=render.IMPLEMENTED_LAYOUTS, help="force a layout")
    parser.add_argument("--min-height", type=int, default=streams.MIN_HEIGHT, help="lowest stream quality to accept (default 720)")
    parser.add_argument("--out", help="output folder (default data/clips/<title>-<id>)")
    parser.add_argument("--mode", choices=["auto", "moments", "drops"], default="auto",
                        help="auto (default: follows the niche); moments: read the words and pick the best talk moments; "
                        "drops: music, concerts and DJ sets, "
                        "cut where the drop lands and the crowd goes off, no text, no AI calls")  # fmt: skip
    parser.add_argument("--count", type=int, default=12, help="drops mode: how many clips (default 12)")
    args = parser.parse_args(argv)
    try:
        result = run(args)
    except (pipeline.PipelineError, PermissionError, ValueError, render.RenderError, streams.LinkError) as exc:
        print(f"ERROR  {exc}", file=sys.stderr)
        return 1
    report(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
