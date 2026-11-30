"""The scraper: YouTube Creative Commons discovery, the rights rule, saving, queueing and the owner's review."""

from __future__ import annotations

import datetime as dt
import urllib.parse

import pytest

from agents import config, db
from clipper import prompt_library as pl
from scraper import agent, review, youtube

TRUSTED = "UCtrusted0000000000000000"
OTHER = "UCother00000000000000000"


def video(
    vid, *, title="How black holes really work", channel=TRUSTED, minutes=45, license="creativeCommon", lang="en", description="A lecture."
):
    return {
        "id": vid,
        "snippet": {
            "title": title,
            "description": description,
            "channelId": channel,
            "channelTitle": "Trusted Science" if channel == TRUSTED else "Some Channel",
            "publishedAt": "2026-10-01T12:00:00Z",
            "defaultAudioLanguage": lang,
            "liveBroadcastContent": "none",
            "tags": ["space", "physics"],
        },
        "contentDetails": {"duration": f"PT{minutes // 60}H{minutes % 60}M5S", "caption": "true"},
        "status": {"license": license, "privacyStatus": "public", "uploadStatus": "processed"},
        "statistics": {"viewCount": "12000"},
    }


VIDEOS = {
    "trusted1": video("trusted1"),
    "untrusted": video("untrusted", channel=OTHER),
    "reupload": video("reupload", description="All credit to the original show. No copyright infringement intended."),
    "short": video("short", minutes=5),
    "music": video("music", title="Space Song (Official Music Video)"),
    "standard": video("standard", license="youtube"),
    "spanish": video("spanish", lang="es"),
    "trusted2": video("trusted2", title="The search for life on Mars"),
}


class FakeYouTube:
    def __init__(self, ids=None):
        self.ids = ids or list(VIDEOS)
        self.calls: list[dict[str, list[str]]] = []

    def __call__(self, url: str):
        query = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
        self.calls.append(query)
        assert query["key"] == ["test-key"]
        if "/search?" in url:
            assert query["videoLicense"] == ["creativeCommon"] and query["type"] == ["video"]
            return {"items": [{"id": {"kind": "youtube#video", "videoId": i}} for i in self.ids]}
        if "/videos?" in url:
            return {"items": [VIDEOS[i] for i in query["id"][0].split(",") if i in VIDEOS]}
        raise AssertionError(f"unexpected call {url}")


def keep_all(system, user):
    return {"keep": True, "language": "en", "niche_fit": 8, "clip_potential": 7, "reason": "A clear expert talk."}


@pytest.fixture()
def niche():
    return pl.load_library().niches["science_space"]


@pytest.fixture()
def cfg():
    return {**config.load()["scraper"], "per_niche_per_run": 5}


def discover(database, niche, cfg, fetch=None, ask=keep_all, queries=("q",)):
    return agent.discover_youtube(
        database, "science_space", niche, {"queries": list(queries)}, cfg,
        key="test-key", fetch=fetch or FakeYouTube(), ask=ask, trusted={TRUSTED: {"note": "makes its own lectures"}},
        today=dt.date(2026, 11, 21),
    )  # fmt: skip


def test_durations_from_the_api():
    assert youtube.duration_seconds("PT1H2M3S") == 3723
    assert youtube.duration_seconds("PT45M") == 2700
    assert youtube.duration_seconds("P1DT1S") == 86401
    assert youtube.duration_seconds("") is None and youtube.duration_seconds("P0D") is None


def test_only_trusted_channels_are_approved(niche, cfg):
    found, held, rejected = discover(db.LocalDB(), niche, cfg)
    assert [s["platform_video_id"] for s in found] == ["trusted1", "trusted2"]
    assert [s["platform_video_id"] for s in held] == ["untrusted", "reupload"]
    why = {r["id"]: r["why"] for r in rejected}
    assert "too short" in why["short"] and "not a talk" in why["music"]
    assert why["standard"] == "not Creative Commons" and why["spanish"] == "language es"
    approved = found[0]
    assert approved["rights_status"] == "approved" and approved["license_type"] == "cc-by"
    assert "status.license = creativeCommon" in approved["rights_proof"] and "trusted list" in approved["rights_proof"]
    assert approved["media_url"] is None and approved["captions_url"] is None  # resolved by the clipper right before use
    assert approved["url"] == "https://www.youtube.com/watch?v=trusted1" and approved["channel_id"] == TRUSTED
    assert "not on the trusted list" in held[0]["notes"]
    assert "possible re-upload" in held[1]["notes"]


def test_discovery_uses_one_search_and_one_details_call_per_query(niche, cfg):
    fetch = FakeYouTube()
    discover(db.LocalDB(), niche, cfg, fetch=fetch)
    assert len(fetch.calls) == 2


def test_quota_held_cap_and_known_videos(niche, cfg):
    database = db.LocalDB()
    capped = {**cfg, "per_niche_per_run": 2, "max_held_per_niche_per_run": 1}
    found, held, _ = discover(database, niche, capped)
    assert [s["platform_video_id"] for s in found] == ["trusted1", "trusted2"]
    assert [s["platform_video_id"] for s in held] == ["untrusted"]  # the re-upload waits: one held video per run here
    agent.save(database, found + held)
    found_again, held_again, _ = discover(database, niche, cfg)
    assert found_again == [] and [s["platform_video_id"] for s in held_again] == ["reupload"]  # saved videos are skipped


def test_discovery_stops_once_the_niche_has_its_approved_source(niche, cfg):
    found, held, _ = discover(db.LocalDB(), niche, {**cfg, "per_niche_per_run": 1})
    assert [s["platform_video_id"] for s in found] == ["trusted1"] and held == []


def test_the_local_model_can_reject(niche, cfg):
    def off_topic(system, user):
        return {"keep": True, "language": "en", "niche_fit": 3, "clip_potential": 8, "reason": "Off topic."}

    found, held, rejected = discover(db.LocalDB(), niche, cfg, ask=off_topic)
    assert found == [] and held == [] and sum("niche fit 3/10" in r["why"] for r in rejected) == 4


def test_save_queues_only_approved_sources(niche, cfg):
    database = db.LocalDB()
    found, held, _ = discover(database, niche, cfg)
    saved = agent.save(database, found + held)
    assert [(s["rights_status"], s["queued_for_clipping"]) for s in saved] == [
        ("approved", True), ("approved", True), ("pending", False), ("pending", False)
    ]  # fmt: skip
    jobs = database.select("jobs")
    assert len(jobs) == 2 and all(j["type"] == "clip" and j["payload"] == {"niche": "science_space"} for j in jobs)
    assert agent.save(database, found) == []  # already recorded


def test_trusting_a_channel_approves_its_held_videos_but_not_reuploads(niche, cfg, tmp_path):
    database = db.LocalDB()
    _, held, _ = discover(database, niche, cfg)
    agent.save(database, held)
    trusted_file = tmp_path / "trusted.yaml"
    trusted_file.write_text("# header kept\n\nchannels: {}\n")
    out = review.trust(database, OTHER, "Makes its own talks", path=trusted_file)
    assert out["approved"] == ["How black holes really work"] and out["name"] == "Some Channel"
    assert youtube.trusted_channels(trusted_file)[OTHER]["note"] == "Makes its own talks"
    assert trusted_file.read_text().startswith("# header kept")
    row = database.select("sources", {"platform_video_id": "untrusted"})[0]
    assert row["rights_status"] == "approved" and "The owner trusted this channel" in row["rights_proof"]
    assert len(database.select("jobs")) == 1
    reupload = database.select("sources", {"platform_video_id": "reupload"})[0]
    assert reupload["rights_status"] == "pending"  # the trusted channel's re-upload still needs a one-by-one approval
    assert review.approve(database, reupload["id"], "")["ok"] is False
    assert review.approve(database, reupload["id"], "Checked: the channel owns the show")["queued_for_clipping"]
    assert review.reject(database, row["id"], "changed my mind")["ok"]
    rejected = db.get_row(database, "sources", row["id"])
    assert rejected["rights_status"] == "rejected" and rejected["status"] == "skipped"  # kept, never deleted


def test_held_lists_what_waits_for_review(niche, cfg):
    database = db.LocalDB()
    _, held, _ = discover(database, niche, cfg)
    agent.save(database, held)
    assert {h["title"] for h in review.held(database)} == {"How black holes really work"}
    assert len(review.held(database)) == 2


def test_filter_prompt_fills_every_placeholder(niche):
    system, user = agent.filter_prompt(niche, {"title": "T", "duration_seconds": 1800, "description": "D"}, ["space"])
    assert "{{" not in system + user and "30 minutes" in user


def test_queries_rotate_by_day():
    queries = ["a", "b", "c"]
    days = {tuple(agent.rotated(queries, dt.date(2026, 11, d))) for d in (21, 22, 23)}
    assert len(days) == 3 and all(sorted(d) == queries for d in days)


def _add_args(**changes):
    base = {
        "page_url": "https://example.org/talks/42", "media_url": "https://example.org/42.mp4",
        "captions_url": "https://example.org/42.vtt", "title": "A talk", "creator": "A university", "niche": "science_space",
        "licence": "cc-by", "campaign_id": None, "rights": "approved", "rights_proof": "", "platform": "other",
        "video_id": None, "description": "",
    }  # fmt: skip
    return agent.argparse.Namespace(**{**base, **changes})


def test_adding_a_pasted_link():
    database = db.LocalDB()
    assert "needs --rights-proof" in agent.cmd_add(database, _add_args())["error"]
    out = agent.cmd_add(database, _add_args(rights_proof="CC BY 4.0 shown on the talk page"))
    assert out["ok"] and out["queued_for_clipping"]
    assert database.select("sources")[0]["platform_video_id"] == "example.org/talks/42"
    assert "already" in agent.cmd_add(database, _add_args(rights_proof="x"))["error"]
    no_file = _add_args(page_url="https://example.org/9", media_url=None, rights_proof="x")
    assert "needed unless" in agent.cmd_add(database, no_file)["error"]


def test_adding_a_youtube_video_needs_only_its_page_link():
    database = db.LocalDB()
    args = _add_args(
        page_url="https://youtu.be/abcDEF12345", media_url=None, captions_url=None, licence="campaign",
        rights_proof="Campaign 'Example Podcast' on Whop allows clips of this episode",
    )  # fmt: skip
    out = agent.cmd_add(database, args)
    row = database.select("sources")[0]
    assert out["ok"] and out["queued_for_clipping"]
    assert row["platform"] == "youtube" and row["platform_video_id"] == "abcDEF12345" and row["media_url"] is None


def test_campaign_niches_and_disabled_niches(monkeypatch):
    cfg = {**config.load()["scraper"], "niches": {
        "music_live": {"campaigns": {}},
        "science_space": {"enabled": False, "youtube_cc": {"queries": ["q"]}},
    }}  # fmt: skip
    monkeypatch.setattr(agent, "settings", lambda: cfg)
    assert agent.configured_niches() == {"music_live": {"campaigns": {}}}
    out = agent.cmd_discover(db.LocalDB(), "music_live", do_save=True)
    assert out["ok"] and out["found"] == [] and "campaign niche" in out["notes"][0]
    assert agent.cmd_discover(db.LocalDB(), "science_space", do_save=False)["ok"] is False  # disabled: not configured
    assert not any("YOUTUBE_API_KEY" in p for p in agent.cmd_check(db.LocalDB())["problems"])  # no YouTube niche enabled
