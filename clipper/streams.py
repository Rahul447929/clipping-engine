"""The links a source is read from: video, audio and captions, resolved right before use.

A source is a set of links and is never saved. Most providers give lasting
links, stored in ``sources.media_url`` and ``sources.captions_url``. YouTube's
stream links last only a few hours and work only from the address that asked
for them, with the same request headers. So a YouTube source keeps only its
page link, and yt-dlp turns it into stream and captions links when they are
needed. Nothing is downloaded: ffmpeg reads only the seconds it needs, and
captions are read into memory.

YouTube serves the picture and the sound as separate streams above 360p, so a
resolved source can have an audio link next to its video link.

    uv run python -m clipper.streams https://www.youtube.com/watch?v=VIDEO_ID
"""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import urllib.parse
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from clipper import reframe

MAX_HEIGHT = 1080
MIN_HEIGHT = 720  # below this a 9:16 crop of a landscape video is too soft (360p leaves a 202x360 window)
YOUTUBE_HOSTS = ("youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be")
ENGLISH = ("en", "en-US", "en-GB", "en-AU", "en-CA", "en-IE", "en-NZ", "en-IN")
_VIDEO_CODECS = ("avc1", "vp09", "vp9", "av01")  # best first: avc1 decodes fastest
_AUDIO_CODECS = ("mp4a", "opus")


class LinkError(RuntimeError):
    pass


@dataclass
class Links:
    video: str
    captions: list[tuple[str, str]]  # (kind, link) to try in order; kind is file, uploaded or auto
    audio: str | None = None
    headers: dict[str, str] = field(default_factory=dict)
    height: int | None = None
    via: str = "stored"  # stored | youtube
    duration: float | None = None
    title: str = ""
    channel: str = ""
    channel_id: str = ""
    description: str = ""
    tags: list[str] = field(default_factory=list)

    @property
    def captions_link(self) -> str:
        return self.captions[0][1]


Extract = Callable[[str], dict[str, Any]]
Opens = Callable[[str], bool]


def is_youtube_url(url: str | None) -> bool:
    host = urllib.parse.urlparse(url or "").netloc.lower()
    return host in YOUTUBE_HOSTS


def video_id(url: str) -> str | None:
    """The 11-character YouTube video id from a watch, share or Shorts link."""
    parsed = urllib.parse.urlparse(url)
    if parsed.netloc.lower() == "youtu.be":
        return parsed.path.strip("/").split("/")[0] or None
    if parsed.path.startswith(("/shorts/", "/live/", "/embed/")):
        return parsed.path.split("/")[2] or None
    return (urllib.parse.parse_qs(parsed.query).get("v") or [None])[0]


def needs_resolving(source: dict[str, Any]) -> bool:
    """True for a YouTube source, which stores only its page link."""
    return not source.get("media_url") and (source.get("platform") == "youtube" or is_youtube_url(source.get("url")))


def resolve(source: dict[str, Any], *, extract: Extract | None = None, opens: Opens | None = None, min_height: int = MIN_HEIGHT) -> Links:
    """The links to read this source from right now."""
    if needs_resolving(source):
        return resolve_youtube(source["url"], extract=extract, opens=opens, min_height=min_height)
    if not source.get("media_url"):
        raise LinkError("the source has no video link and is not a YouTube page")
    if not source.get("captions_url"):
        raise LinkError("the source has no captions link")
    return Links(video=source["media_url"], captions=[("file", source["captions_url"])])


# ---------------------------------------------------------------------------
# YouTube, through yt-dlp
# ---------------------------------------------------------------------------


# The proof-of-origin token helper (bgutil-ytdlp-pot-provider): a small local server yt-dlp's plugin asks
# for tokens, so YouTube serves sharp streams instead of refusing them. Installed outside the project.
TOKEN_HELPER_DIR = Path(
    os.environ.get("CLIPPER_POT_SERVER") or Path.home() / ".local/share/clipping-engine/pot-provider/bgutil-ytdlp-pot-provider-2.0.2/server"
)
TOKEN_HELPER_PORT = 4416
TOKEN_HELPER_LOG = Path(__file__).resolve().parent.parent / "data" / "logs" / "pot-provider.log"


def _port_open(port: int) -> bool:
    with socket.socket() as sock:
        sock.settimeout(0.5)
        return sock.connect_ex(("127.0.0.1", port)) == 0


def ensure_token_helper(wait_s: float = 15.0) -> str:
    """Start the token helper if it is installed and not running. Returns 'running', 'started' or 'missing'."""
    if _port_open(TOKEN_HELPER_PORT):
        return "running"
    main = TOKEN_HELPER_DIR / "build" / "main.js"
    if not main.exists():
        return "missing"
    TOKEN_HELPER_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(TOKEN_HELPER_LOG, "a", encoding="utf-8") as log:
        subprocess.Popen(["node", str(main)], cwd=TOKEN_HELPER_DIR, stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    deadline = time.time() + wait_s
    while time.time() < deadline:
        if _port_open(TOKEN_HELPER_PORT):
            return "started"
        time.sleep(0.3)
    return "missing"


_INFO: dict[str, dict[str, Any]] = {}  # one lookup per video per run (picking the niche, then clipping), never more


def extract_info(url: str) -> dict[str, Any]:
    """yt-dlp's description of a YouTube video: formats and captions with their links. Downloads nothing."""
    if url not in _INFO:
        _INFO[url] = _extract_info(url)
    return _INFO[url]


def _extract_info(url: str) -> dict[str, Any]:
    import yt_dlp  # imported here: only YouTube sources need it

    helper = ensure_token_helper()
    options = {
        "quiet": True,
        "no_warnings": True,
        "skip_download": True,
        "noplaylist": True,
        "js_runtimes": {"node": {}},  # YouTube needs a JavaScript runtime; Node is installed, Deno is not
        "socket_timeout": 30,
    }
    if helper != "missing":  # with tokens available, also ask as the mobile web player, which uses them
        options["extractor_args"] = {"youtube": {"player_client": ["default", "mweb"]}}
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            return ydl.sanitize_info(ydl.extract_info(url, download=False))
    except yt_dlp.utils.DownloadError as exc:
        raise LinkError(f"yt-dlp could not read {url}: {exc}") from exc


def _opens(url: str) -> bool:
    """Whether ffmpeg can open this link (YouTube refuses some formats with 403)."""
    cmd = [reframe.ffprobe_path(), "-v", "error", *reframe.input_args(url), "-show_entries", "format=duration", "-of", "csv=p=0", url]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30, check=False).returncode == 0
    except subprocess.TimeoutExpired:
        return False


def _rank(codec: str | None, order: tuple[str, ...]) -> int:
    codec = (codec or "").lower()
    return next((i for i, prefix in enumerate(order) if codec.startswith(prefix)), len(order))


def _plain(fmt: dict[str, Any]) -> bool:
    """A real format: an https link, not AI-upscaled, not dynamic-range-compressed audio."""
    fid = str(fmt.get("format_id") or "")
    note = str(fmt.get("format_note") or "").lower()
    return (
        bool(fmt.get("url")) and fmt.get("protocol") in ("https", "http") and not fid.endswith(("-sr", "-drc")) and "upscaled" not in note
    )


def video_order(formats: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Video formats up to 1080p, best first: highest real resolution, then the easiest codec."""
    usable = [
        f for f in formats
        if _plain(f) and f.get("vcodec") not in (None, "none") and (f.get("height") or 0) <= MAX_HEIGHT and f.get("height")
    ]  # fmt: skip
    return sorted(usable, key=lambda f: (-(f.get("height") or 0), _rank(f.get("vcodec"), _VIDEO_CODECS), -(f.get("tbr") or 0)))


def audio_order(formats: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Audio-only formats, best first: the original language track, AAC before Opus, higher bitrate first."""
    usable = [f for f in formats if _plain(f) and f.get("vcodec") in (None, "none") and f.get("acodec") not in (None, "none")]
    return sorted(
        usable,
        key=lambda f: (
            -(f.get("language_preference") or 0),
            "original" not in str(f.get("format_note") or "").lower(),
            _rank(f.get("acodec"), _AUDIO_CODECS),
            -(f.get("abr") or 0),
        ),
    )


def _track(tracks: list[dict[str, Any]]) -> str | None:
    """The SRT link of a captions track (VTT if there is no SRT), never a machine translation."""
    own = [t for t in tracks if t.get("url") and "tlang=" not in t["url"]]
    for ext in ("srt", "vtt"):
        for t in own:
            if t.get("ext") == ext:
                return t["url"]
    return None


def captions_order(info: dict[str, Any]) -> list[tuple[str, str]]:
    """English captions to try in order: the uploader's own first, then YouTube's automatic ones."""
    out: list[tuple[str, str]] = []
    uploaded = info.get("subtitles") or {}
    for lang in [*ENGLISH, *sorted(k for k in uploaded if k.startswith("en-") and k not in ENGLISH)]:
        if lang in uploaded and (link := _track(uploaded[lang])):
            out.append(("uploaded", link))
    auto = info.get("automatic_captions") or {}
    for lang in ("en-orig", "en"):
        if lang in auto and (link := _track(auto[lang])):
            out.append(("auto", link))
            break
    return out


def resolve_youtube(
    url: str,
    *,
    extract: Extract | None = None,
    opens: Opens | None = None,
    streams: bool = True,
    min_height: int = MIN_HEIGHT,
    need_captions: bool = True,
) -> Links:
    """Stream and captions links for a YouTube video. With ``streams=False`` only the captions are looked up.

    The picture must be at least ``min_height`` lines tall. A video that is
    smaller is no use (``LinkError`` "clips need at least"); a video whose
    sharper streams YouTube refuses right now can be tried again later (it
    often refuses them without a proof-of-origin token).
    """
    info = (extract or extract_info)(url)
    if info.get("live_status") in ("is_live", "is_upcoming", "post_live"):
        raise LinkError(f"the video is {info['live_status'].replace('_', ' ')}, not a finished upload")
    captions = captions_order(info)
    if not captions and need_captions:  # music drops listen instead of reading, so they can do without
        raise LinkError("the video has no English captions")
    links = Links(
        video="",
        captions=captions,
        via="youtube",
        duration=info.get("duration"),
        title=info.get("title") or "",
        channel=info.get("channel") or info.get("uploader") or "",
        channel_id=info.get("channel_id") or "",
        description=info.get("description") or "",
        tags=[str(t) for t in (info.get("tags") or [])][:30],
    )
    if not streams:
        return links
    formats = info.get("formats") or []
    check = opens or _opens
    candidates = video_order(formats)
    best = max((f.get("height") or 0 for f in candidates), default=0)
    if best < min_height:
        raise LinkError(f"the video is only {best}p; clips need at least {min_height}p for a sharp vertical crop")
    for video in candidates:
        if (video.get("height") or 0) < min_height:
            break
        headers = dict(video.get("http_headers") or {})
        reframe.use_headers(video["url"], headers)
        if not check(video["url"]):
            continue
        links.video, links.headers, links.height = video["url"], headers, video.get("height")
        if video.get("acodec") not in (None, "none"):
            return links  # a combined format carries its own sound
        for audio in audio_order(formats):
            reframe.use_headers(audio["url"], dict(audio.get("http_headers") or headers))
            if check(audio["url"]):
                links.audio = audio["url"]
                return links
        raise LinkError("YouTube refused every audio stream of this video")
    raise LinkError(
        f"YouTube refused every stream of {min_height}p or more for this video right now (it often does without a "
        "proof-of-origin token); try again at the next run"
    )


def main(argv: list[str] | None = None) -> int:
    url = (argv if argv is not None else sys.argv[1:])[0]
    links = resolve({"platform": "youtube", "url": url})
    print(
        json.dumps(
            {
                "height": links.height,
                "duration": links.duration,
                "channel": links.channel,
                "has_audio_stream": bool(links.audio),
                "captions": [kind for kind, _ in links.captions],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
