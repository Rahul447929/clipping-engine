"""YouTube Creative Commons videos, found with the official YouTube Data API v3.

Discovery reads only the official API with an API key (YOUTUBE_API_KEY in .env):
``search.list`` with ``videoLicense=creativeCommon``, then ``videos.list`` for the
licence, length, language and channel of each result. Nothing is downloaded and
yt-dlp is not used here: the clipper resolves the stream and captions links of
an approved source right before it clips it (``clipper/streams.py``).

Rights: YouTube does not check that an uploader owns what they mark Creative
Commons, so the licence field alone does not approve a video. A video is
approved only when YouTube lists it as Creative Commons, its channel is on the
owner's trusted list (``agents/trusted_channels.yaml``), and its title and
description show no sign of a re-upload. Every other Creative Commons video is
held as ``pending`` for the owner's review (``python -m scraper.review``).
"""

from __future__ import annotations

import datetime as dt
import json
import re
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any

import yaml

from agents.env import REPO

API = "https://www.googleapis.com/youtube/v3"
TRUSTED_FILE = REPO / "agents" / "trusted_channels.yaml"
CC = "creativeCommon"
# Phrases that suggest the uploader does not own the video. A hit holds the video for review.
REUPLOAD_SIGNS = (
    "re-upload",
    "reupload",
    "re upload",
    "i do not own",
    "i don't own",
    "not my video",
    "not my content",
    "all rights reserved",
    "all rights belong",
    "rights belong to",
    "copyright belongs",
    "credit to",
    "credits to",
    "full credit",
    "fair use",
    "no copyright infringement",
    "copyright infringement intended",
    "used with permission",
    "courtesy of",
)

FetchJson = Callable[[str], dict[str, Any]]


class QuotaError(RuntimeError):
    pass


def fetch_json(url: str) -> dict[str, Any]:
    request = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        if exc.code == 403 and ("quota" in body.lower() or "rateLimit" in body):
            raise QuotaError("the YouTube Data API daily quota is used up; it resets at midnight Pacific time") from exc
        if exc.code in (400, 403) and "API key" in body:
            raise QuotaError("YOUTUBE_API_KEY is not valid for the YouTube Data API v3") from exc
        raise


def _url(path: str, params: dict[str, Any], key: str) -> str:
    return f"{API}/{path}?" + urllib.parse.urlencode({**{k: v for k, v in params.items() if v is not None}, "key": key})


def search(
    query: str,
    key: str,
    *,
    fetch: FetchJson = fetch_json,
    duration: str = "long",
    region: str = "US",
    published_after: str | None = None,
    max_results: int = 50,
) -> list[str]:
    """Video ids of Creative Commons videos for a query (one search.list call)."""
    data = fetch(
        _url(
            "search",
            {
                "part": "id",
                "type": "video",
                "q": query,
                "videoLicense": CC,
                "videoDuration": duration,  # long: over 20 min; medium: 4-20 min; any
                "relevanceLanguage": "en",
                "regionCode": region,
                "safeSearch": "moderate",
                "publishedAfter": published_after,
                "maxResults": max_results,
            },
            key,
        )
    )
    return [item["id"]["videoId"] for item in data.get("items", []) if item.get("id", {}).get("videoId")]


def videos(ids: list[str], key: str, *, fetch: FetchJson = fetch_json) -> list[dict[str, Any]]:
    """Full details for up to 50 videos per call (videos.list, 1 quota unit per call)."""
    out: list[dict[str, Any]] = []
    for start in range(0, len(ids), 50):
        batch = ids[start : start + 50]
        data = fetch(_url("videos", {"part": "snippet,contentDetails,status,statistics", "id": ",".join(batch)}, key))
        out += data.get("items", [])
    return out


_DURATION = re.compile(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?")


def duration_seconds(iso: str | None) -> int | None:
    """ISO 8601 duration (``PT1H2M3S``) in seconds."""
    match = _DURATION.fullmatch(iso or "")
    if not match or not any(match.groups()):
        return None
    days, hours, minutes, seconds = (int(g or 0) for g in match.groups())
    return (days * 86400 + hours * 3600 + minutes * 60 + seconds) or None


def language(video: dict[str, Any]) -> str | None:
    snippet = video.get("snippet", {})
    lang = snippet.get("defaultAudioLanguage") or snippet.get("defaultLanguage")
    return lang.split("-")[0].lower() if lang else None


def reupload_signs(video: dict[str, Any]) -> list[str]:
    snippet = video.get("snippet", {})
    text = f"{snippet.get('title', '')}\n{snippet.get('description', '')}".lower()
    return [sign for sign in REUPLOAD_SIGNS if sign in text]


def trusted_channels(path: Path = TRUSTED_FILE) -> dict[str, dict[str, Any]]:
    """Channels the owner has checked: they make the Creative Commons videos they upload."""
    if not path.exists():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return dict(data.get("channels") or {})


def page_url(video_id: str) -> str:
    return f"https://www.youtube.com/watch?v={video_id}"


def to_source(video: dict[str, Any], niche_id: str, trusted: dict[str, Any], today: dt.date | None = None) -> dict[str, Any]:
    """A sources row for a Creative Commons video: approved for a trusted channel, else held for review."""
    snippet, status = video.get("snippet", {}), video.get("status", {})
    vid, channel_id = video["id"], snippet.get("channelId") or ""
    channel = snippet.get("channelTitle") or channel_id
    checked = (today or dt.date.today()).isoformat()
    url = page_url(vid)
    proof = (
        f"YouTube lists this video under Creative Commons Attribution, reuse allowed (YouTube Data API status.license = "
        f"creativeCommon, checked {checked}). Uploaded by the channel {channel} ({channel_id}) at {url}. "
        "CC BY: credit the creator and link the original."
    )
    problems = []
    if status.get("license") != CC:
        problems.append(f"the licence is '{status.get('license')}', not Creative Commons")
    if signs := reupload_signs(video):
        problems.append("the title or description says " + ", ".join(f"'{s}'" for s in signs[:3]) + " (a possible re-upload)")
    if channel_id not in trusted:
        problems.append(f"the channel {channel} is not on the trusted list yet: check that it makes its own videos")
    approved = not problems
    if approved:
        proof += (
            f" The channel is on the owner's trusted list (agents/trusted_channels.yaml): {trusted[channel_id].get('note') or 'checked'}."
        )
    return {
        "url": url,
        "platform": "youtube",
        "platform_video_id": vid,
        "channel_id": channel_id,
        "creator": channel,
        "niche": niche_id,
        "title": snippet.get("title") or vid,
        "description": (snippet.get("description") or "")[:2000],
        "language": language(video),
        "published_at": snippet.get("publishedAt"),
        "duration_seconds": duration_seconds(video.get("contentDetails", {}).get("duration")),
        "license_type": "cc-by",
        "rights_status": "approved" if approved else "pending",
        "rights_proof": proof,
        "media_url": None,  # resolved by the clipper right before use; YouTube stream links expire
        "captions_url": None,
        "discovered_by": "youtube_cc",
        "notes": None if approved else "held for rights review: " + "; ".join(problems),
    }


def problem(video: dict[str, Any], cfg: dict[str, Any]) -> str | None:
    """Rules that need no model: licence, live status, length and language."""
    snippet, details, status = video.get("snippet", {}), video.get("contentDetails", {}), video.get("status", {})
    if status.get("license") != CC:
        return "not Creative Commons"
    if status.get("privacyStatus") not in (None, "public") or status.get("uploadStatus") not in (None, "processed"):
        return "not a public, processed upload"
    if snippet.get("liveBroadcastContent") not in (None, "none"):
        return "a live or upcoming stream"
    seconds = duration_seconds(details.get("duration"))
    if not seconds:
        return "length unknown"
    if seconds < cfg["min_duration_s"]:
        return f"too short for a full video ({seconds // 60} min)"
    if seconds > cfg["max_duration_s"]:
        return f"too long ({seconds // 60} min)"
    lang = language(video)
    if lang and lang not in cfg["languages"]:
        return f"language {lang}"
    return None
