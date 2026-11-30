"""Eyes' sight: contact sheets and frames from the source, and how they reach Claude."""

from __future__ import annotations

import json
import subprocess

import pytest

from clipper import eyes, pipeline, reframe
from clipper import judge as jd
from clipper import prompt_library as pl
from tests.helpers import segments_from_text


@pytest.fixture(scope="module")
def video(tmp_path_factory):
    path = tmp_path_factory.mktemp("eyes") / "test.mp4"
    cmd = [
        reframe.ffmpeg_path(),
        "-v",
        "error",
        "-y",
        "-f",
        "lavfi",
        "-i",
        "testsrc=size=640x360:rate=25:duration=8",
        "-pix_fmt",
        "yuv420p",
        str(path),
    ]
    subprocess.run(cmd, check=True)
    return path


def test_sample_times_spread_inside_the_window():
    assert eyes.sample_times(10, 18, 4) == [11.0, 13.0, 15.0, 17.0]


def test_a_contact_sheet_is_one_small_image_of_four_frames(video, tmp_path):
    import cv2

    info = reframe.probe_video(video)
    path = eyes.contact_sheet(video, info, 1.0, 7.0, tmp_path / "c01.jpg", 4)
    image = cv2.imread(str(path))
    assert image.shape[:2] == (540, 960)  # 2 x 2 tiles of 480 x 270: about 700 image tokens
    frames = eyes.clip_frames(video, info, 1.0, 7.0, tmp_path / "edit", "c01", 3)
    assert len(frames) == 3 and cv2.imread(str(frames[0])).shape[1] == 960
    blocks = eyes.image_blocks([("Candidate c01: contact sheet", path)])
    assert blocks[0] == {"type": "text", "text": "Candidate c01: contact sheet"} and blocks[1]["source"]["media_type"] == "image/jpeg"


def test_prompts_say_what_claude_can_see_only_when_it_sees():
    lib, judge = pl.load_library(), jd.load_judge()
    lines = pl.lines_from_segments(lib, segments_from_text("standup_set.txt"))
    src = {"title": "Set", "rights_status": "approved", "license_type": "campaign", "duration_seconds": 600}
    cands = pl.merge_candidates(
        lib, [{"start_line": 3, "end_line": 9, "score": 8, "rank": 1, "quote": "", "about": "x", "type": "one_liner"}], lines, "comedy"
    )
    blind = jd.build_judge(lib, judge, "stage_talk", "comedy", src, lines, cands)
    seeing = jd.build_judge(lib, judge, "stage_talk", "comedy", src, lines, cands, sight_frames=4)
    assert "What you can see" not in blind.system and "contact sheet: 4 frames" in seeing.system
    assert "\n\n# What our editor can add" in seeing.system


def test_images_go_to_claude_as_stream_json(monkeypatch):
    seen = {}

    class Done:
        returncode, stderr = 0, ""
        stdout = "\n".join([json.dumps({"type": "system"}), json.dumps({"type": "result", "result": "ok", "usage": {"output_tokens": 5}})])

    def fake_run(cmd, **kw):
        seen["cmd"], seen["input"] = cmd, kw["input"]
        return Done()

    monkeypatch.setattr(pipeline.subprocess, "run", fake_run)
    log = []
    image = {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": "AA=="}}
    assert pipeline.ask_claude(pl.Prompt("judge", "system", "the transcript", {}, {}), None, log, images=[image]) == "ok"
    assert "--input-format" in seen["cmd"] and "stream-json" in seen["cmd"]
    message = json.loads(seen["input"])
    assert message["message"]["content"][0] == {"type": "text", "text": "the transcript"} and message["message"]["content"][1] == image
    assert log[0]["images"] == 1


def test_sight_is_read_from_models_yaml(monkeypatch):
    monkeypatch.setattr(
        pipeline, "models", lambda: {"eyes": {"judge": {"enabled": True, "frames": 4}, "final_pick": {"enabled": False, "frames": 3}}}
    )
    assert pipeline.sight_setting("judge") == 4 and pipeline.sight_setting("final_pick") == 0 and pipeline.sight_setting("screen") == 0
