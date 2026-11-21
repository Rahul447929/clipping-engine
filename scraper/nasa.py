"""NASA Image and Video Library: NASA-made videos with captions, no API key.

API: https://images-api.nasa.gov. NASA media are generally not subject to
copyright in the US (NASA Media Usage Guidelines), so a NASA-made video is
recorded as public domain and approved, with the item page as proof. Items can
still contain material NASA did not make: anything whose title, description or
credits mention copyright, a courtesy credit, a news agency or "all rights
reserved" is held for a person to review instead (rights_status 'pending').
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request
from collections.abc import Callable
from typing import Any

API = "https://images-api.nasa.gov"
GUIDELINES = "https://www.nasa.gov/nasa-brand-center/images-and-media/"
USER_AGENT = "clipping-engine-scraper/0.1"
MEDIA_PREFERENCE = ("~large.mp4", "~medium.mp4", "~orig.mp4")
THIRD_PARTY = (
    "©",
    "copyright",
    "courtesy of",
    "all rights reserved",
    "used with permission",
    "licensed from",
    "getty",
    "reuters",
    "associated press",
    "ap photo",
    "shutterstock",
)
CENTERS = {
    "AFRC": "NASA Armstrong Flight Research Center",
    "ARC": "NASA Ames Research Center",
    "GRC": "NASA Glenn Research Center",
    "GSFC": "NASA Goddard Space Flight Center",
    "HQ": "NASA Headquarters",
    "JPL": "NASA Jet Propulsion Laboratory",
    "JSC": "NASA Johnson Space Center",
    "KSC": "NASA Kennedy Space Center",
    "LARC": "NASA Langley Research Center",
    "MSFC": "NASA Marshall Space Flight Center",
    "SSC": "NASA Stennis Space Center",
}
CREDIT_KEYS = ("AVAIL:Photographer", "XMP:Credit", "IPTC:Credit", "XMP:Rights", "EXIF:Copyright", "XMP:UsageTerms", "IPTC:CopyrightNotice")

FetchJson = Callable[[str], Any]


def fetch_json(url: str) -> Any:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read())


def search(query: str, *, page_size: int = 100, fetch: FetchJson = fetch_json) -> list[dict[str, Any]]:
    """Video items for a query, newest first as the API returns them."""
    url = f"{API}/search?" + urllib.parse.urlencode({"q": query, "media_type": "video", "page_size": page_size})
    items = fetch(url).get("collection", {}).get("items", [])
    return [item["data"][0] for item in items if item.get("data")]


def _https(href: str) -> str:
    """https, with the path percent-encoded: NASA ids (and so file paths) can contain spaces."""
    parts = urllib.parse.urlsplit(href)
    path = urllib.parse.quote(urllib.parse.unquote(parts.path), safe="/~-._")
    return urllib.parse.urlunsplit(("https", parts.netloc, path, parts.query, ""))


def links(nasa_id: str, *, fetch: FetchJson = fetch_json) -> dict[str, str | None]:
    """The direct video link, the captions link and the metadata link of one item."""
    hrefs = [_https(item["href"]) for item in fetch(f"{API}/asset/{urllib.parse.quote(nasa_id)}").get("collection", {}).get("items", [])]
    media = next((h for suffix in MEDIA_PREFERENCE for h in hrefs if h.endswith(suffix)), None)
    captions = next((h for h in hrefs if h.lower().endswith(".srt")), None) or next((h for h in hrefs if h.lower().endswith(".vtt")), None)
    meta = next((h for h in hrefs if h.endswith("metadata.json")), None)
    return {"media_url": media, "captions_url": captions, "metadata_url": meta}


def duration_seconds(meta: dict[str, Any]) -> float | None:
    for key in ("QuickTime:Duration", "QuickTime:MediaDuration", "QuickTime:TrackDuration", "XMP:Duration"):
        value = meta.get(key)
        if isinstance(value, dict) and "Value" in value and "Scale" in value:
            return float(value["Value"]) * float(value["Scale"])
        if isinstance(value, (int, float)):
            return float(value)
        if isinstance(value, str):
            text = value.strip()
            if re.fullmatch(r"\d+(:\d{1,2}){1,2}(\.\d+)?", text):
                total = 0.0
                for part in text.split(":"):
                    total = total * 60 + float(part)
                return total
            if match := re.fullmatch(r"([\d.]+)\s*s", text):
                return float(match.group(1))
    return None


def language(meta: dict[str, Any]) -> str | None:
    code = meta.get("QuickTime:MediaLanguageCode") or meta.get("XMP:Language")
    return str(code).lower() if code and str(code).lower() not in ("und", "unknown") else None


def third_party_marks(*texts: str | None) -> list[str]:
    joined = " ".join(t for t in texts if t).lower()
    return [mark for mark in THIRD_PARTY if mark in joined]


def page_url(nasa_id: str) -> str:
    return f"https://images.nasa.gov/details/{urllib.parse.quote(nasa_id)}"


def creator(item: dict[str, Any]) -> str:
    center = str(item.get("center") or "").upper()
    return CENTERS.get(center, f"NASA {center}".strip())


def to_source(item: dict[str, Any], link: dict[str, str | None], meta: dict[str, Any], niche: str) -> dict[str, Any]:
    """A sources row. Approved with proof when nothing points at third-party material, else held for review."""
    nasa_id = item["nasa_id"]
    credits = " ".join(str(meta.get(k) or "") for k in CREDIT_KEYS)
    marks = third_party_marks(item.get("title"), item.get("description"), credits)
    date = str(item.get("date_created") or "")[:10]
    duration = duration_seconds(meta)
    proof = (
        f"NASA-produced video ({creator(item)}, {date or 'date unknown'}); public domain under the NASA Media Usage Guidelines "
        f"({GUIDELINES}); item page {page_url(nasa_id)}. No NASA logo or endorsement implied."
    )
    return {
        "url": page_url(nasa_id),
        "platform": "nasa",
        "platform_video_id": nasa_id,
        "creator": creator(item),
        "niche": niche,
        "title": (item.get("title") or nasa_id)[:300],
        "duration_seconds": round(duration) if duration else None,
        "license_type": "public-domain",
        "rights_status": "pending" if marks else "approved",
        "rights_proof": proof,
        "media_url": link["media_url"],
        "captions_url": link["captions_url"],
        "description": (item.get("description") or "")[:4000],
        "language": language(meta),
        "published_at": item.get("date_created"),
        "discovered_by": "nasa",
        "notes": f"held for rights review: mentions {', '.join(marks)}" if marks else None,
    }
