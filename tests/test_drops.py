"""Music drops: find where the bass slams back in, cut a no-text vertical clip, show it on the page."""

from __future__ import annotations

import subprocess

import pytest

from clipper import app, drops, reframe


@pytest.fixture(scope="module")
def set_with_a_drop(tmp_path_factory):
    """60 s: a quiet breakdown, then at 30 s the bass slams in (and the crowd noise rises)."""
    path = tmp_path_factory.mktemp("drops") / "set.mp4"
    sound = "aevalsrc=if(lt(t\\,30)\\,0.04\\,0.8)*sin(2*PI*55*t)+if(lt(t\\,30)\\,0.01\\,0.15)*sin(2*PI*1800*t):s=44100:d=60"
    cmd = [reframe.ffmpeg_path(), "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=1280x720:rate=25:duration=60",
           "-f", "lavfi", "-i", sound, "-ac", "2", "-shortest", "-pix_fmt", "yuv420p", "-c:a", "aac", str(path)]  # fmt: skip
    subprocess.run(cmd, check=True)
    return path


def test_the_drop_is_found_where_the_bass_comes_back(set_with_a_drop):
    bass, high = drops.band_levels(set_with_a_drop)
    found = drops.find_drops(bass, high)
    assert found and abs(found[0].at - 30.0) <= 1.5
    assert found[0].bass_jump_db > 10 and found[0].crowd_db > 0


def test_a_9_by_16_window_follows_the_action():
    info = {"width": 1920, "height": 1080}
    assert drops.crop_x(info, 0.5) == (606, 1080, 657)
    assert drops.crop_x(info, 0.0)[2] == 0 and drops.crop_x(info, 1.0)[2] == 1920 - 606
    assert drops.crop_x({"width": 1080, "height": 1920}, 0.3) == (1080, 1920, 0)  # already vertical


def test_a_drop_run_cuts_vertical_clips_with_no_text(set_with_a_drop, tmp_path):
    source = {
        "title": "Test set",
        "url": "https://example.org/set",
        "rights_status": "approved",
        "rights_proof": "owner",
        "license_type": "campaign",
    }
    summary = drops.run(str(set_with_a_drop), None, source, tmp_path / "run", "music_live", count=2, say=lambda m: None)
    assert summary["mode"] == "drops" and summary["clips"] and summary["model_calls"] == []
    clip = tmp_path / "run" / summary["clips"][0]["folder"] / "clip.mp4"
    info = reframe.probe_video(clip)
    assert (info["width"], info["height"]) == (1080, 1920) and 15 <= info["duration"] <= 20 and info["has_audio"]
    shown = app.results(tmp_path / "run")
    assert shown["ready"] and shown["clips"][0]["hook_card"] == "" and "Drop at" in shown["clips"][0]["reason"]


def test_drops_refuse_unapproved_sources(tmp_path):
    with pytest.raises(PermissionError):
        drops.run("x", None, {"rights_status": "pending"}, tmp_path, say=lambda m: None)


def test_wide_crowd_shots_are_letterboxed_not_cropped():
    wide, spot = drops.Drop(at=10, bass_jump_db=6, crowd_db=3, spread=0.27), drops.Drop(at=10, bass_jump_db=6, crowd_db=3, spread=0.08)
    landscape, vertical = {"width": 1920, "height": 1080}, {"width": 1080, "height": 1920}
    assert drops.letterboxed(landscape, wide) and not drops.letterboxed(landscape, spot) and not drops.letterboxed(vertical, wide)
