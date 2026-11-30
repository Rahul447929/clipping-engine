"""Resolving a source's links: stored links as they are, YouTube pages through yt-dlp (faked here)."""

from __future__ import annotations

import pytest

from clipper import pipeline, reframe, streams
from clipper import prompt_library as pl

HEADERS = {"User-Agent": "Mozilla/5.0 test", "Accept": "*/*", "Sec-Fetch-Mode": "navigate"}


def fmt(fid, *, height=None, vcodec="none", acodec="none", note="", tbr=0, abr=0, lang_pref=None):
    return {
        "format_id": fid, "url": f"https://rr1.googlevideo.com/videoplayback?itag={fid}", "protocol": "https",
        "height": height, "vcodec": vcodec, "acodec": acodec, "format_note": note, "tbr": tbr, "abr": abr,
        "language_preference": lang_pref, "http_headers": HEADERS,
    }  # fmt: skip


FORMATS = [
    fmt("18", height=360, vcodec="avc1.42001E", acodec="mp4a.40.2"),
    fmt("136", height=720, vcodec="avc1.4D401F", tbr=1500),
    fmt("247", height=720, vcodec="vp9", tbr=1400),
    fmt("399-sr", height=1080, vcodec="av01.0.08M", note="1080p, AI-upscaled"),
    fmt("2160", height=2160, vcodec="vp9"),
    fmt("140", acodec="mp4a.40.2", abr=128),
    fmt("140-drc", acodec="mp4a.40.2", abr=128, note="medium, DRC"),
    fmt("251", acodec="opus", abr=140),
]


def info(**changes):
    base = {
        "title": "A talk", "duration": 3600, "channel": "Trusted Science", "channel_id": "UC1", "live_status": "not_live",
        "formats": FORMATS,
        "subtitles": {
            "fr": [{"ext": "srt", "url": "https://www.youtube.com/api/timedtext?lang=fr&fmt=srt"}],
            "en-GB": [{"ext": "vtt", "url": "https://www.youtube.com/api/timedtext?lang=en-GB&fmt=vtt"}],
        },
        "automatic_captions": {
            "en": [
                {"ext": "srt", "url": "https://www.youtube.com/api/timedtext?lang=en&kind=asr&fmt=srt&tlang=en"},
                {"ext": "srt", "url": "https://www.youtube.com/api/timedtext?lang=en&kind=asr&fmt=srt"},
            ],
            "de": [{"ext": "srt", "url": "https://www.youtube.com/api/timedtext?lang=en&kind=asr&fmt=srt&tlang=de"}],
        },
    }  # fmt: skip
    return {**base, **changes}


def test_video_and_audio_order():
    assert [f["format_id"] for f in streams.video_order(FORMATS)] == ["136", "247", "18"]  # no 4K, no AI upscale
    assert [f["format_id"] for f in streams.audio_order(FORMATS)] == ["140", "251"]  # no dynamic-range-compressed track


def test_captions_prefer_the_uploaders_english_then_automatic_never_translations():
    assert streams.captions_order(info()) == [
        ("uploaded", "https://www.youtube.com/api/timedtext?lang=en-GB&fmt=vtt"),
        ("auto", "https://www.youtube.com/api/timedtext?lang=en&kind=asr&fmt=srt"),
    ]


def test_resolve_falls_back_when_youtube_refuses_a_stream():
    refused = {"https://rr1.googlevideo.com/videoplayback?itag=136", "https://rr1.googlevideo.com/videoplayback?itag=140"}
    links = streams.resolve(
        {"platform": "youtube", "url": "https://www.youtube.com/watch?v=abcDEF12345"},
        extract=lambda url: info(), opens=lambda url: url not in refused,
    )  # fmt: skip
    assert links.video.endswith("itag=247") and links.audio.endswith("itag=251") and links.height == 720
    assert links.via == "youtube" and links.captions_link.endswith("lang=en-GB&fmt=vtt")
    assert "-user_agent" in reframe.input_args(links.video) and "Mozilla/5.0 test" in reframe.input_args(links.audio)


def test_a_combined_format_needs_no_audio_stream():
    links = streams.resolve_youtube(
        "https://youtu.be/x", extract=lambda url: info(formats=[FORMATS[0]]), opens=lambda url: True, min_height=360
    )
    assert links.video.endswith("itag=18") and links.audio is None


def test_resolve_errors():
    with pytest.raises(streams.LinkError, match="no English captions"):
        streams.resolve_youtube("u", extract=lambda url: info(subtitles={}, automatic_captions={}), opens=lambda url: True)
    with pytest.raises(streams.LinkError, match="is live"):
        streams.resolve_youtube("u", extract=lambda url: info(live_status="is_live"), opens=lambda url: True)
    with pytest.raises(streams.LinkError, match="refused every stream of 720p"):
        streams.resolve_youtube("u", extract=lambda url: info(), opens=lambda url: False)
    only_360 = lambda url: not url.endswith(("itag=136", "itag=247"))
    with pytest.raises(streams.LinkError, match="refused every stream of 720p"):
        streams.resolve_youtube("u", extract=lambda url: info(), opens=only_360)
    assert streams.resolve_youtube("u", extract=lambda url: info(), opens=only_360, min_height=360).video.endswith("itag=18")
    with pytest.raises(streams.LinkError, match="only 360p; clips need at least 720p"):
        streams.resolve_youtube("u", extract=lambda url: info(formats=[FORMATS[0], *FORMATS[5:]]), opens=lambda url: True)
    only_captions = streams.resolve_youtube("u", extract=lambda url: info(), opens=lambda url: False, streams=False)
    assert only_captions.video == "" and only_captions.captions


def test_stored_links_are_used_as_they_are():
    links = streams.resolve({"platform": "other", "media_url": "https://x.org/a.mp4", "captions_url": "https://x.org/a.srt"})
    assert (links.video, links.captions, links.audio, links.via) == (
        "https://x.org/a.mp4",
        [("file", "https://x.org/a.srt")],
        None,
        "stored",
    )
    with pytest.raises(streams.LinkError):
        streams.resolve({"platform": "other", "media_url": "https://x.org/a.mp4"})


def test_youtube_ids_and_hosts():
    assert streams.video_id("https://www.youtube.com/watch?v=abcDEF12345&t=3") == "abcDEF12345"
    assert streams.video_id("https://youtu.be/abcDEF12345") == "abcDEF12345"
    assert streams.video_id("https://www.youtube.com/shorts/abcDEF12345") == "abcDEF12345"
    assert streams.needs_resolving({"platform": "youtube", "url": "https://www.youtube.com/watch?v=a"})
    assert not streams.needs_resolving({"platform": "youtube", "url": "u", "media_url": "https://x.org/a.mp4"})


def test_headers_are_sent_only_for_their_link():
    reframe.use_headers("https://a.example/v", {"User-Agent": "UA", "Accept": "*/*"})
    args = reframe.input_args("https://a.example/v")
    assert args[args.index("-user_agent") + 1] == "UA" and args[args.index("-headers") + 1] == "Accept: */*\r\n"
    assert "-headers" not in reframe.input_args("https://b.example/v") and reframe.input_args("/tmp/local.mp4") == []


def test_read_captions_tries_the_next_track_when_one_holds_no_speech(tmp_path):
    lib = pl.load_library()
    sounds = tmp_path / "sounds.srt"
    sounds.write_text("1\n00:00:50,000 --> 00:00:52,000\n(YAWNS)\n")
    words = " ".join(["word"] * 150)
    speech = tmp_path / "speech.srt"
    speech.write_text("".join(f"{i + 1}\n00:{i:02d}:00,000 --> 00:{i:02d}:59,000\n{words}\n\n" for i in range(10)))
    lines, link, kind = pipeline.read_captions(lib, [("uploaded", str(sounds)), ("auto", str(speech))], 600)
    assert kind == "auto" and link == str(speech) and lines
    with pytest.raises(pipeline.PipelineError, match="almost no speech"):
        pipeline.read_captions(lib, [("uploaded", str(sounds))], 600)


def test_music_led_niches_accept_captions_that_are_mostly_music(tmp_path):
    lib = pl.load_library()
    assert pipeline.min_words_per_min(lib, "music_live") == pipeline.MIN_WORDS_PER_MIN_MUSIC_LED
    assert pipeline.min_words_per_min(lib, "comedy_entertainment") == pipeline.MIN_CAPTION_WORDS_PER_MIN
    assert pipeline.min_words_per_min(lib, None) == pipeline.MIN_CAPTION_WORDS_PER_MIN
    concert = tmp_path / "concert.srt"  # 14 words a minute, like the 161-minute concert that was refused
    concert.write_text("".join(f"{i + 1}\n00:{i:02d}:00,000 --> 00:{i:02d}:30,000\n[Music] {' '.join(['la'] * 14)}\n\n" for i in range(30)))
    with pytest.raises(pipeline.PipelineError, match="needs 40 a minute"):
        pipeline.read_captions(lib, str(concert), 1800)
    lines, _, _ = pipeline.read_captions(lib, str(concert), 1800, pipeline.min_words_per_min(lib, "music_live"))
    assert lines


def test_the_token_helper_is_started_only_when_installed_and_not_running(monkeypatch, tmp_path):
    started = []
    monkeypatch.setattr(streams, "_port_open", lambda port: bool(started))
    monkeypatch.setattr(streams.subprocess, "Popen", lambda *a, **k: started.append(a[0]))
    monkeypatch.setattr(streams, "TOKEN_HELPER_LOG", tmp_path / "pot.log")
    monkeypatch.setattr(streams, "TOKEN_HELPER_DIR", tmp_path / "missing")
    assert streams.ensure_token_helper(wait_s=0.1) == "missing" and started == []
    server = tmp_path / "server"
    (server / "build").mkdir(parents=True)
    (server / "build" / "main.js").write_text("// helper")
    monkeypatch.setattr(streams, "TOKEN_HELPER_DIR", server)
    assert streams.ensure_token_helper(wait_s=1) == "started" and started[0][0] == "node"
    assert streams.ensure_token_helper() == "running" and len(started) == 1
