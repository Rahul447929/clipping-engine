"""The owner's saved Reels per niche reach every Claude step that chooses clips."""

from __future__ import annotations

from clipper import judge as jd
from clipper import prompt_library as pl


def test_campaign_niches_carry_the_owners_saved_reels():
    lib = pl.load_library()
    for nid in ("comedy_entertainment", "film_tv_pop_culture", "us_sports", "music_live", "streamer_clips"):
        assert lib.niches[nid].get("owner_reference"), nid
    assert pl.owner_bar(lib, None) == "" and pl.owner_bar(lib, "science_space") == ""


def test_the_screen_and_the_judge_see_the_bar():
    lib = pl.load_library()
    lines = [{"n": i, "start": i * 3.0, "end": i * 3.0 + 3, "text": f"line {i}"} for i in range(20)]
    cands = [{"id": f"c{i}", "start_line": i, "end_line": i + 4, "approx_s": 15} for i in range(0, 15, 5)]
    source = {"title": "t", "duration_seconds": 60, "rights_status": "approved"}
    screen = pl.build_screen(lib, "comedy", source, lines, cands, niche_id="comedy_entertainment")
    assert "Pickup lines" in screen.system
    assert "Pickup lines" not in pl.build_screen(lib, "comedy", source, lines, cands).system
    assert "Pickup lines" in jd._niche_line(lib, "comedy_entertainment")
