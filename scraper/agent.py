"""Tools for the scraper agent (.claude/agents/scraper.md).

    uv run python -m scraper.agent check                    # ready to run?
    uv run python -m scraper.agent start                    # opens a row in agent_runs and prints its id
    uv run python -m scraper.agent niches                   # the niches to fill, with this run's quota
    uv run python -m scraper.agent discover NICHE           # finds new full videos (nothing is saved)
    uv run python -m scraper.agent discover NICHE --save    # records them and queues the approved ones for the clipper
    uv run python -m scraper.agent finish RUN_ID --status done --summary "..." --counts '{...}'

A person can also add a video by its links (for example a campaign video):

    uv run python -m scraper.agent add --page-url URL --media-url VIDEO_LINK --captions-url CAPTIONS_LINK \\
        --title "..." --creator "..." --niche science_space --licence cc-by --rights approved --rights-proof "..."

A YouTube video needs only its page link: the clipper resolves the stream and
captions links right before it clips.

Discovery uses YouTube Creative Commons videos (``youtube.py``, the official
YouTube Data API, needs YOUTUBE_API_KEY in .env). A video is approved only when
its channel is on the owner's trusted list; every other one is held as pending
for the owner to review with ``python -m scraper.review``, a command this agent
is not allowed to run.

Every command prints one JSON object. Nothing is downloaded: a source is a set
of links, and the clipper reads only the seconds it needs. A source is queued
for clipping only when rights_status = 'approved' with recorded proof.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

from agents import config, db, env
from clipper import pipeline, streams
from clipper import prompt_library as pl
from scraper import youtube

AGENT = "scraper"
PROMPTS = Path(__file__).parent / "prompts"
NOT_TALK = (
    "b-roll",
    "broll",
    "b roll",
    "animation",
    "time-lapse",
    "timelapse",
    "raw footage",
    "launch replay",
    "music video",
    "official video",
    "official audio",
    "lyric video",
    "lyrics",
    "trailer",
    "sonification",
    "#shorts",
)
FILTER_SCHEMA = {
    "type": "object",
    "properties": {
        "keep": {"type": "boolean"},
        "language": {"type": "string"},
        "niche_fit": {"type": "integer", "minimum": 0, "maximum": 10},
        "clip_potential": {"type": "integer", "minimum": 0, "maximum": 10},
        "reason": {"type": "string"},
    },
    "required": ["keep", "language", "niche_fit", "clip_potential", "reason"],
}
MIN_NICHE_FIT = 6
MIN_CLIP_POTENTIAL = 5


class ScraperError(RuntimeError):
    pass


def settings() -> dict[str, Any]:
    return config.load()["scraper"]


def emit(obj: dict[str, Any]) -> None:
    print(json.dumps(obj, ensure_ascii=False, default=str))


# ---------------------------------------------------------------------------
# The local model's check
# ---------------------------------------------------------------------------


def _fill(template: str, values: dict[str, Any]) -> str:
    text = template
    for key, value in values.items():
        text = text.replace("{{" + key + "}}", str(value))
    if "{{" in text:
        raise ScraperError(f"unfilled placeholder in the filter prompt: {re.findall(r'{{(\w+)}}', text)}")
    return text


def filter_prompt(niche: dict[str, Any], source: dict[str, Any], keywords: list[str] | None) -> tuple[str, str]:
    system = _fill(
        (PROMPTS / "filter.system.md").read_text(encoding="utf-8"),
        {
            "niche_name": niche["name"],
            "niche_summary": niche.get("summary", ""),
            "audience": niche.get("audience", ""),
            "look_for": "; ".join(niche.get("extra_look_for") or []) or "strong standalone moments",
            "avoid": "; ".join(niche.get("extra_avoid") or []) or "nothing extra",
        },
    )
    user = _fill(
        (PROMPTS / "filter.user.md").read_text(encoding="utf-8"),
        {
            "title": source["title"],
            "creator": source.get("creator") or "unknown",
            "minutes": round((source.get("duration_seconds") or 0) / 60),
            "language": source.get("language") or "not given",
            "keywords": ", ".join((keywords or [])[:15]) or "none",
            "description": (source.get("description") or "")[:1200] or "none",
        },
    )
    return system, user


def ask_local_model(system: str, user: str) -> dict[str, Any]:
    body = {
        "model": pipeline.LLAMA_MODEL,
        "stream": False,
        "format": FILTER_SCHEMA,
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
        "options": {"temperature": 0.1, "num_ctx": 4096, "num_predict": 200},
    }
    request = urllib.request.Request(pipeline.OLLAMA_URL, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            out = json.loads(response.read())
    except urllib.error.URLError as exc:
        raise ScraperError(f"the local model is not reachable at {pipeline.OLLAMA_URL}: start Ollama ({exc.reason})") from exc
    return pl.parse_json(out["message"]["content"])


def model_verdict(answer: dict[str, Any]) -> tuple[bool, str]:
    if not answer.get("keep"):
        return False, f"local model: {answer.get('reason', 'not a good source')}"
    if not str(answer.get("language", "")).lower().startswith("en"):
        return False, f"local model: language {answer.get('language')}"
    if int(answer.get("niche_fit", 0)) < MIN_NICHE_FIT:
        return False, f"local model: niche fit {answer.get('niche_fit')}/10"
    if int(answer.get("clip_potential", 0)) < MIN_CLIP_POTENTIAL:
        return False, f"local model: clip potential {answer.get('clip_potential')}/10"
    return True, f"local model: fit {answer['niche_fit']}/10, clip potential {answer['clip_potential']}/10. {answer.get('reason', '')}"


# ---------------------------------------------------------------------------
# Discovery
# ---------------------------------------------------------------------------


def rotated(queries: list[str], today: dt.date | None = None) -> list[str]:
    """Start at a different query each day, so runs do not keep re-reading the same results."""
    if not queries:
        return []
    start = (today or dt.date.today()).toordinal() % len(queries)
    return queries[start:] + queries[:start]


def known_ids(database: db.Database, platform: str, video_ids: list[str]) -> set[str]:
    if not video_ids:
        return set()
    rows = database.select("sources", {"platform": platform, "platform_video_id": ("in", video_ids)}, columns="platform_video_id")
    return {row["platform_video_id"] for row in rows}


def discover_youtube(
    database: db.Database,
    niche_id: str,
    niche: dict[str, Any],
    provider_cfg: dict[str, Any],
    cfg: dict[str, Any],
    *,
    key: str,
    fetch: youtube.FetchJson = youtube.fetch_json,
    ask=ask_local_model,
    trusted: dict[str, Any] | None = None,
    today: dt.date | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Creative Commons videos for a niche: (approved, held for review, rejected).

    Uses the official API only (one search.list and one videos.list call per
    query); yt-dlp is not touched until the clipper clips an approved source.
    """
    trusted = youtube.trusted_channels() if trusted is None else trusted
    found: list[dict[str, Any]] = []
    held: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    seen: set[str] = set()
    checked = 0
    queries = rotated(provider_cfg.get("queries") or [], today)[: cfg.get("searches_per_niche_per_run", 2)]

    def full() -> bool:
        return len(found) >= cfg["per_niche_per_run"] or checked >= cfg["max_checked_per_run"]

    for query in queries:
        if full():
            break
        ids = [i for i in youtube.search(query, key, fetch=fetch, duration=provider_cfg.get("duration", "long"),
                                         region=provider_cfg.get("region", "US")) if i not in seen]  # fmt: skip
        seen.update(ids)
        old = known_ids(database, "youtube", ids)
        for video in youtube.videos([i for i in ids if i not in old], key, fetch=fetch):
            if full():
                break
            title = video.get("snippet", {}).get("title") or video["id"]
            if any(word in title.lower() for word in NOT_TALK):
                rejected.append({"id": video["id"], "title": title, "why": "title says it is not a talk (music, trailer, footage)"})
                continue
            if problem := youtube.problem(video, cfg):
                rejected.append({"id": video["id"], "title": title, "why": problem})
                continue
            source = youtube.to_source(video, niche_id, trusted, today)
            approved = source["rights_status"] == "approved"
            if not approved and len(held) >= cfg.get("max_held_per_niche_per_run", 3):
                continue  # enough waiting for review from this run
            checked += 1
            keep, why = model_verdict(ask(*filter_prompt(niche, source, video.get("snippet", {}).get("tags"))))
            if not keep:
                rejected.append({"id": video["id"], "title": title, "why": why})
                continue
            row = {**source, "notes": "; ".join(n for n in (source.get("notes"), why) if n), "query": query}
            (found if approved else held).append(row)
    return found, held, rejected


def save(database: db.Database, sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Record new sources; queue a clip job for each approved one."""
    saved = []
    for source in sources:
        row = {k: v for k, v in source.items() if k != "query"}
        inserted = database.insert("sources", [row], on_conflict="platform,platform_video_id")
        if not inserted:
            continue
        record = inserted[0]
        job = None
        if record["rights_status"] == "approved":
            job = db.queue_job(database, "clip", record["id"], {"niche": record.get("niche")})
            database.update("sources", {"id": record["id"]}, {"status": "queued"})
        saved.append(
            {
                "id": record["id"],
                "title": record["title"],
                "minutes": round((record.get("duration_seconds") or 0) / 60),
                "rights_status": record["rights_status"],
                "queued_for_clipping": bool(job),
                "notes": record.get("notes"),
            }
        )
    return saved


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------


CAMPAIGN_NOTE = (
    "campaign niche: nothing to search. Its videos come from the clipping campaigns the owner has joined; "
    "add each one by hand with scraper.agent add --licence campaign"
)


def configured_niches() -> dict[str, Any]:
    """The niches the scraper fills this run (a niche with `enabled: false` is kept in the config but skipped)."""
    niches = settings().get("niches") or {}
    return {
        name: {k: v for k, v in (providers or {}).items() if k != "enabled"}
        for name, providers in niches.items()
        if (providers or {}).get("enabled", True)
    }


def youtube_key() -> str | None:
    return env.get("YOUTUBE_API_KEY")


def cmd_check(database: db.Database) -> dict[str, Any]:
    problems = []
    uses_youtube = any("youtube_cc" in providers for providers in configured_niches().values())
    if uses_youtube and not youtube_key():
        problems.append("YOUTUBE_API_KEY is missing from .env: create an API key for the YouTube Data API v3 in Google Cloud")
    try:
        database.select("sources", columns="id", limit=1)
    except db.DatabaseError as exc:
        problems.append(str(exc))
    lib = pl.load_library()
    for niche in configured_niches():
        if niche not in lib.niches:
            problems.append(f"agents/config.yaml names niche '{niche}', which has no profile in clipper/prompts/niches/")
    try:
        with urllib.request.urlopen(pipeline.OLLAMA_URL.replace("/api/chat", "/api/tags"), timeout=5) as response:
            if pipeline.LLAMA_MODEL not in [m.get("name") for m in json.loads(response.read()).get("models", [])]:
                problems.append(f"the local model {pipeline.LLAMA_MODEL} is not installed in Ollama")
    except (urllib.error.URLError, TimeoutError, OSError):
        problems.append("Ollama is not running (start the Ollama app)")
    return {"ready": not problems, "problems": problems, "niches": list(configured_niches())}


def cmd_niches() -> dict[str, Any]:
    cfg = settings()
    return {
        "niches": [{"niche": n, "providers": list(p), "quota": cfg["per_niche_per_run"]} for n, p in configured_niches().items()],
    }


def cmd_discover(database: db.Database, niche_id: str, do_save: bool) -> dict[str, Any]:
    providers = configured_niches().get(niche_id)
    if providers is None:
        return {"ok": False, "error": f"niche '{niche_id}' is not in agents/config.yaml"}
    lib = pl.load_library()
    if niche_id not in lib.niches:
        return {"ok": False, "error": f"niche '{niche_id}' has no profile in clipper/prompts/niches/"}
    found, held, rejected, unknown, notes = [], [], [], [], []
    for provider, provider_cfg in providers.items():
        if provider == "campaigns":
            notes.append(CAMPAIGN_NOTE)
        elif provider == "youtube_cc":
            key = youtube_key()
            if not key:
                return {"ok": False, "kind": "setup", "stop_run": True, "error": "YOUTUBE_API_KEY is missing from .env"}
            try:
                more, wait, out = discover_youtube(database, niche_id, lib.niches[niche_id], provider_cfg or {}, settings(), key=key)
            except youtube.QuotaError as exc:
                return {"ok": False, "kind": "youtube_quota", "stop_run": True, "error": str(exc)}
            found += more
            held += wait
            rejected += out
        else:
            unknown.append(provider)
    saved = save(database, found + held) if do_save else []
    return {
        "ok": True,
        "niche": niche_id,
        "found": [
            {k: s.get(k) for k in ("platform_video_id", "title", "duration_seconds", "rights_status", "notes", "query")} for s in found
        ],
        "held_for_review": [{k: s.get(k) for k in ("platform_video_id", "title", "creator", "notes")} for s in held],
        "saved": saved,
        "rejected": rejected[:40],
        "rejected_count": len(rejected),
        "unknown_providers": unknown,
        "notes": notes,
    }


def cmd_add(database: db.Database, args: argparse.Namespace) -> dict[str, Any]:
    lib = pl.load_library()
    if args.niche not in lib.niches:
        return {"ok": False, "error": f"unknown niche '{args.niche}'"}
    if args.rights == "approved" and not args.rights_proof.strip():
        return {"ok": False, "error": "an approved source needs --rights-proof"}
    on_youtube = streams.is_youtube_url(args.page_url)
    if not on_youtube and not (args.media_url and args.captions_url):
        return {"ok": False, "error": "--media-url and --captions-url are needed unless --page-url is a YouTube video"}
    parsed = urllib.parse.urlparse(args.page_url)
    video_id = args.video_id or (streams.video_id(args.page_url) if on_youtube else None) or (parsed.netloc + parsed.path).rstrip("/")
    row = {
        "url": args.page_url,
        "platform": "youtube" if on_youtube else args.platform,
        "platform_video_id": video_id,
        "creator": args.creator,
        "niche": args.niche,
        "title": args.title,
        "license_type": args.licence,
        "campaign_id": args.campaign_id,
        "rights_status": args.rights,
        "rights_proof": args.rights_proof or None,
        "media_url": args.media_url,
        "captions_url": args.captions_url,
        "description": args.description,
        "discovered_by": "manual",
    }
    saved = save(database, [row])
    if not saved:
        return {"ok": False, "error": "this video is already in sources"}
    return {"ok": True, **saved[0]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m scraper.agent", description="Tools for the scraper agent.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="is everything ready?")
    sub.add_parser("start", help="open a run in agent_runs")
    sub.add_parser("niches", help="the niches to fill this run")
    discover = sub.add_parser("discover", help="find new full videos for a niche")
    discover.add_argument("niche")
    discover.add_argument("--save", action="store_true", help="record them and queue the approved ones for clipping")
    add = sub.add_parser("add", help="add one video by its links")
    add.add_argument("--page-url", required=True, help="the public page of the video (used for the credit line)")
    add.add_argument("--media-url", help="direct link to the video file (not for a YouTube video)")
    add.add_argument("--captions-url", help="link to SRT or WebVTT captions (not for a YouTube video)")
    add.add_argument("--title", required=True)
    add.add_argument("--creator", required=True)
    add.add_argument("--niche", required=True)
    add.add_argument("--licence", "--license", dest="licence", choices=["campaign", "cc-by", "cc-by-sa", "cc0", "public-domain"])
    add.add_argument("--campaign-id", help="campaigns.id when the right to clip comes from a clipping program")
    add.add_argument("--rights", choices=["approved", "pending"], required=True)
    add.add_argument("--rights-proof", default="", help="where the right to clip comes from")
    add.add_argument("--platform", default="other", choices=["youtube", "vimeo", "archive_org", "wikimedia", "other"])
    add.add_argument("--video-id", help="the platform's video id (default: taken from the page link)")
    add.add_argument("--description", default="")
    finish = sub.add_parser("finish", help="close the run with a summary")
    finish.add_argument("run_id")
    finish.add_argument("--status", choices=["done", "stopped", "failed"], required=True)
    finish.add_argument("--summary", required=True)
    finish.add_argument("--counts", default="{}")
    args = parser.parse_args(argv)

    try:
        database = db.connect()
        if args.command == "check":
            out = cmd_check(database)
        elif args.command == "start":
            out = {"run": db.start_run(database, AGENT)}
        elif args.command == "niches":
            out = cmd_niches()
        elif args.command == "discover":
            out = cmd_discover(database, args.niche, args.save)
        elif args.command == "add":
            out = cmd_add(database, args)
        else:
            db.finish_run(database, args.run_id, args.status, args.summary, json.loads(args.counts))
            out = {"ok": True}
    except db.DatabaseError as exc:
        emit({"ok": False, "kind": "database", "stop_run": True, "error": str(exc)[:600]})
        return 1
    except ScraperError as exc:
        emit({"ok": False, "kind": "local_model_down", "stop_run": True, "error": str(exc)[:600]})
        return 1
    except urllib.error.HTTPError as exc:
        emit({"ok": False, "kind": "provider", "stop_run": False, "error": f"a provider refused the request: {exc}"[:600]})
        return 1
    except (urllib.error.URLError, TimeoutError) as exc:
        emit({"ok": False, "kind": "network", "stop_run": False, "error": f"a provider did not answer: {exc}"[:600]})
        return 1
    emit(out)
    return 0 if out.get("ok", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
