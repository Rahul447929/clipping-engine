"""The one-command clipper: niche resolution, rights, and what reaches the pipeline (no model or network calls)."""

from __future__ import annotations

import argparse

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


def test_without_proof_the_run_records_the_owners_confirmation(monkeypatch, tmp_path):
    seen = {}
    monkeypatch.setattr(streams, "resolve_youtube", lambda url, **kw: streams.Links(video="v", captions=[("auto", "c")], via="youtube"))
    monkeypatch.setattr(
        pipeline, "clip_from_link", lambda url, source, *a, **k: seen.update(source=source) or {"classification": {}, "clips": []}
    )
    clip.run(args(proof=None, out=str(tmp_path)))
    assert seen["source"]["rights_status"] == "approved" and seen["source"]["license_type"] == "campaign"
    assert (
        seen["source"]["rights_proof"].startswith("Added by the owner on ")
        and "confirms the right to clip" in seen["source"]["rights_proof"]
    )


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


def test_every_claude_call_uses_opus_at_medium_effort(monkeypatch):
    claude = pipeline.models()["claude"]
    assert {t: (c["model"], c["effort"]) for t, c in claude.items()} == dict.fromkeys(
        ("screen", "judge", "final_pick", "niche_draft", "pick_niche"), ("claude-opus-5-5", "medium")
    )
    seen = {}

    class Done:
        returncode, stderr, stdout = 0, "", '{"result": "{}", "usage": {"output_tokens": 3}}'

    def fake_run(cmd, **kw):
        seen["cmd"] = cmd
        return Done()

    monkeypatch.setattr(pipeline.subprocess, "run", fake_run)
    log = []
    pipeline.ask_claude(pipeline.pl.Prompt("judge", "system", "user", {}, {}), None, log)
    cmd = seen["cmd"]
    assert cmd[cmd.index("--model") + 1] == "claude-opus-5-5" and cmd[cmd.index("--effort") + 1] == "medium"
    assert log[0]["model"] == "claude-opus-5-5" and log[0]["effort"] == "medium"


def test_with_no_niche_claude_picks_the_niche_and_the_mode(monkeypatch, tmp_path):
    info = streams.Links(video="", captions=[], via="youtube", title="Dom Dolla b2b live at a festival", channel="Festival TV",
                         description="Full DJ set", tags=["techno", "live"], duration=5400)  # fmt: skip
    monkeypatch.setattr(streams, "resolve_youtube", lambda url, **kw: info)
    asked = {}

    def fake_claude(prompt, user, log, **kw):
        asked["prompt"] = prompt
        return '{"niche": "music_live", "mode": "drops", "why": "a festival DJ set"}'

    monkeypatch.setattr(pipeline, "ask_claude", fake_claude)
    ran = {}
    monkeypatch.setattr(clip, "run_drops", lambda a, source, niche, how, started: ran.update(niche=niche, how=how, mode=a.mode) or {})
    clip.run(args(niche="auto", mode="auto", out=str(tmp_path)))
    assert ran == {"niche": "music_live", "how": "picked by Claude: a festival DJ set", "mode": "drops"}
    assert asked["prompt"].stage == "pick_niche" and "Dom Dolla" in asked["prompt"].user and "music_live" in asked["prompt"].system


def test_a_chosen_niche_or_mode_overrides_the_pick(monkeypatch, tmp_path):
    monkeypatch.setattr(pipeline, "ask_claude", lambda *a, **k: (_ for _ in ()).throw(AssertionError("no call expected")))
    ran = {}
    monkeypatch.setattr(clip, "run_drops", lambda a, source, niche, how, started: ran.update(niche=niche, mode=a.mode) or {})
    clip.run(args(niche="music_live", mode="auto", out=str(tmp_path)))
    assert ran == {"niche": "music_live", "mode": "drops"}


def test_an_answer_outside_the_library_is_refused():
    from clipper import prompt_library as pl

    lib = pl.load_library()
    assert pl.check_pick_niche(lib, {"niche": "cooking_food", "mode": "weird", "why": "a recipe"}) == (
        "cooking_food",
        "moments",
        "a recipe",
    )
    assert pl.check_pick_niche(lib, {"niche": "made_up"}) is None
