"""The scraper: NASA's library, the rule and model checks, saving and queueing."""

from __future__ import annotations

import datetime as dt
import json
from pathlib import Path

import pytest

from agents import config, db
from clipper import prompt_library as pl
from scraper import agent, nasa

NASA = Path(__file__).parent / "fixtures" / "nasa"
EP58 = "GSFC_NSL_EuropaClipper_EP58"
PANEL = "HQ_Partner_Panel"


def fake_fetch(url: str):
    if "/search?" in url:
        return json.loads((NASA / "search.json").read_text())
    if url.endswith(f"/asset/{EP58}"):
        return json.loads((NASA / "asset_ep58.json").read_text())
    if url.endswith(f"{EP58}/metadata.json"):
        return json.loads((NASA / "metadata_ep58.json").read_text())
    if url.endswith(f"/asset/{PANEL}"):
        base = f"http://images-assets.nasa.gov/video/{PANEL}/{PANEL}"
        return {
            "collection": {
                "items": [
                    {"href": f"{base}~large.mp4"},
                    {"href": f"{base}.vtt"},
                    {"href": f"http://images-assets.nasa.gov/video/{PANEL}/metadata.json"},
                ]
            }
        }
    if url.endswith(f"{PANEL}/metadata.json"):
        return {"QuickTime:Duration": "0:32:10", "QuickTime:MediaLanguageCode": "eng"}
    raise AssertionError(f"unexpected fetch {url}")


def short_captions(url):
    """Speech at a normal rate: 150 words a minute for an hour."""
    line = " ".join(["word"] * 150)
    return "".join(f"{i + 1}\n{i // 60:02d}:{i % 60:02d}:00,000 --> {i // 60:02d}:{i % 60:02d}:59,000\n{line}\n\n" for i in range(30))


def keep_all(system, user):
    return {"keep": True, "language": "en", "niche_fit": 8, "clip_potential": 7, "reason": "Experts answer questions live."}


@pytest.fixture()
def niche():
    return pl.load_library().niches["science_space"]


@pytest.fixture()
def cfg():
    return {**config.load()["scraper"], "per_niche_per_run": 5}


def test_durations_languages_and_marks():
    assert nasa.duration_seconds({"QuickTime:Duration": "1:00:19"}) == 3619
    assert nasa.duration_seconds({"QuickTime:Duration": "12.5 s"}) == 12.5
    assert nasa.duration_seconds({"XMP:Duration": {"Scale": 0.001, "Value": 60000}}) == 60
    assert nasa.duration_seconds({}) is None
    assert nasa.language({"QuickTime:MediaLanguageCode": "eng"}) == "eng" and nasa.language({"QuickTime:MediaLanguageCode": "und"}) is None
    assert nasa.third_party_marks("Footage courtesy of ESA", None, "© 2024") == ["©", "courtesy of"]


def test_links_pick_the_large_file_and_captions():
    link = nasa.links(EP58, fetch=fake_fetch)
    assert link["media_url"] == f"https://images-assets.nasa.gov/video/{EP58}/{EP58}~large.mp4"
    assert link["captions_url"].endswith(".srt") and link["metadata_url"].startswith("https://")


def test_a_nasa_video_becomes_an_approved_source_with_proof():
    item = next(i["data"][0] for i in fake_fetch("/search?")["collection"]["items"] if i["data"][0]["nasa_id"] == EP58)
    source = nasa.to_source(item, nasa.links(EP58, fetch=fake_fetch), fake_fetch(f"x/{EP58}/metadata.json"), "science_space")
    assert source["rights_status"] == "approved" and source["license_type"] == "public-domain"
    assert "NASA Media Usage Guidelines" in source["rights_proof"] and source["url"] in source["rights_proof"]
    assert source["creator"] == "NASA Goddard Space Flight Center" and source["duration_seconds"] == 3619
    held = nasa.to_source(
        {**item, "description": "Includes footage courtesy of a TV network."}, nasa.links(EP58, fetch=fake_fetch), {}, "science_space"
    )
    assert held["rights_status"] == "pending" and "courtesy of" in held["notes"]


def test_discover_keeps_talks_and_drops_footage(niche, cfg):
    database = db.LocalDB()
    found, rejected = agent.discover_nasa(
        database, "science_space", niche, ["NASA Science Live"], cfg, fetch=fake_fetch, ask=keep_all, read_text=short_captions
    )
    assert [s["platform_video_id"] for s in found] == [EP58, PANEL]
    assert any("footage" in r["why"] for r in rejected)  # the animations
    panel = found[1]
    assert panel["rights_status"] == "pending" and "rights review" in panel["notes"]
    assert "fit 8/10" in found[0]["notes"]


def test_discover_respects_the_quota_and_known_sources(niche, cfg):
    database = db.LocalDB()
    one = {**cfg, "per_niche_per_run": 1}
    found, _ = agent.discover_nasa(database, "science_space", niche, ["q"], one, fetch=fake_fetch, ask=keep_all, read_text=short_captions)
    assert len(found) == 1
    agent.save(database, found)
    found_again, _ = agent.discover_nasa(
        database, "science_space", niche, ["q"], one, fetch=fake_fetch, ask=keep_all, read_text=short_captions
    )
    assert [s["platform_video_id"] for s in found_again] == [PANEL]  # EP58 is already known


def test_the_local_model_can_reject(niche, cfg):
    def reject(system, user):
        assert "Science and space" in system and "Title: " in user
        return {"keep": True, "language": "en", "niche_fit": 4, "clip_potential": 8, "reason": "Mostly launch logistics."}

    found, rejected = agent.discover_nasa(
        db.LocalDB(), "science_space", niche, ["q"], cfg, fetch=fake_fetch, ask=reject, read_text=short_captions
    )
    assert found == [] and any("niche fit 4/10" in r["why"] for r in rejected)


def test_rules_check_length_language_and_captions(cfg):
    base = {"media_url": "m", "captions_url": "c", "duration_seconds": 1800, "language": "eng"}
    assert agent.rule_problem(base, cfg) is None
    assert "too short" in agent.rule_problem({**base, "duration_seconds": 120}, cfg)
    assert "language" in agent.rule_problem({**base, "language": "spa"}, cfg)
    assert "captions" in agent.rule_problem({**base, "captions_url": None}, cfg)


def test_save_queues_only_approved_sources(niche, cfg):
    database = db.LocalDB()
    found, _ = agent.discover_nasa(database, "science_space", niche, ["q"], cfg, fetch=fake_fetch, ask=keep_all, read_text=short_captions)
    saved = agent.save(database, found)
    assert [(s["rights_status"], s["queued_for_clipping"]) for s in saved] == [("approved", True), ("pending", False)]
    jobs = database.select("jobs")
    assert len(jobs) == 1 and jobs[0]["type"] == "clip" and jobs[0]["payload"] == {"niche": "science_space"}
    assert agent.save(database, found) == []  # already recorded


def test_filter_prompt_fills_every_placeholder(niche):
    system, user = agent.filter_prompt(niche, {"title": "T", "duration_seconds": 1800, "description": "D"}, ["space"])
    assert "{{" not in system + user and "30 minutes" in user


def test_queries_rotate_by_day():
    queries = ["a", "b", "c"]
    days = {tuple(agent.rotated(queries, dt.date(2026, 11, d))) for d in (21, 22, 23)}
    assert len(days) == 3 and all(sorted(d) == queries for d in days)


def test_adding_a_pasted_link(niche):
    database = db.LocalDB()
    args = agent.argparse.Namespace(
        page_url="https://example.org/talks/42", media_url="https://example.org/42.mp4", captions_url="https://example.org/42.vtt",
        title="A talk", creator="A university", niche="science_space", licence="cc-by", campaign_id=None, rights="approved",
        rights_proof="", platform="other", video_id=None, description="",
    )  # fmt: skip
    assert "needs --rights-proof" in agent.cmd_add(database, args)["error"]
    args.rights_proof = "CC BY 4.0 shown on the talk page"
    out = agent.cmd_add(database, args)
    assert out["ok"] and out["queued_for_clipping"]
    assert database.select("sources")[0]["platform_video_id"] == "example.org/talks/42"
    assert "already" in agent.cmd_add(database, args)["error"]


def test_captions_from_another_cut_are_rejected(niche, cfg):
    def long_captions(url):
        return "1\n02:10:00,000 --> 02:10:05,000\nThank you.\n"  # 2 h 10 min, for videos of 32 and 60 min

    found, rejected = agent.discover_nasa(
        db.LocalDB(), "science_space", niche, ["q"], cfg, fetch=fake_fetch, ask=keep_all, read_text=long_captions
    )
    assert found == [] and sum("do not match the video" in r["why"] for r in rejected) == 2


def test_placeholder_captions_are_rejected(niche, cfg):
    def ambient(url):
        return "1\n00:00:01,000 --> 00:00:30,000\n[ambient]...\n"

    found, rejected = agent.discover_nasa(
        db.LocalDB(), "science_space", niche, ["q"], cfg, fetch=fake_fetch, ask=keep_all, read_text=ambient
    )
    assert found == [] and sum("almost no speech" in r["why"] for r in rejected) == 2
