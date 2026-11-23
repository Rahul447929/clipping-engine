"""The one-command clipper: niche resolution, rights, and what reaches the pipeline (no model or network calls)."""

from __future__ import annotations

import argparse

import pytest

from clipper import clip, pipeline, streams


def args(**changes):
    base = {
        "link": "https://www.youtube.com/watch?v=abcDEF12345", "niche": "comedy_entertainment", "proof": "My own campaign",
        "licence": "campaign", "campaign": None, "campaign_rules": None, "captions": None, "title": None, "creator": None,
        "description": "", "layout": None, "min_height": 720, "out": None,
    }  # fmt: skip
    return argparse.Namespace(**{**base, **changes})


def test_a_library_niche_is_used_as_it_is():
    assert clip.resolve_niche("music_live", []) == ("music_live", "from the library")


def test_a_description_is_drafted_by_claude_and_an_existing_match_is_reused(monkeypatch):
    monkeypatch.setattr(pipeline, "ask_claude", lambda *a, **k: '{"id": "us_sports"}')
    assert clip.resolve_niche("US sports talk for fans abroad", []) == ("us_sports", "an existing niche matched the description")


def test_proof_is_required():
    with pytest.raises(PermissionError):
        clip.run(args(proof="  "))


def test_a_youtube_link_reaches_the_pipeline_with_the_niche_and_the_campaign(monkeypatch, tmp_path):
    links = streams.Links(video="https://v/x", audio="https://a/x", captions=[("auto", "https://c/x")], via="youtube",
                          title="Crowd work night", channel="A Comedian")  # fmt: skip
    monkeypatch.setattr(streams, "resolve_youtube", lambda url, **kw: links)
    seen = {}

    def fake_clip(url, source, captions, out_dir, niche, layout, **kw):
        seen.update(url=url, source=source, captions=captions, niche=niche, **kw)
        return {"classification": {}, "clips": []}

    monkeypatch.setattr(pipeline, "clip_from_link", fake_clip)
    rules = tmp_path / "brief.txt"
    rules.write_text("Clips under 45 s. Tag #ad.")
    out = clip.run(args(campaign="Comic X", campaign_rules=str(rules), out=str(tmp_path / "out")))
    assert out["niche"] == "comedy_entertainment"
    assert seen["source"]["title"] == "Crowd work night" and seen["source"]["rights_status"] == "approved"
    assert seen["source"]["rights_proof"] == "My own campaign" and seen["source"]["license_type"] == "campaign"
    assert seen["audio_url"] == "https://a/x" and seen["links_via"] == "youtube"
    assert seen["campaign"] == {"name": "Comic X", "rules": "Clips under 45 s. Tag #ad."}
