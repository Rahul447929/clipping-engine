"""Tests for the renderer: edit timeline, captions, reframing and the ffmpeg render."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest

from clipper import captions as cap
from clipper import prompt_library as pl
from clipper import reframe, render
from clipper.timeline import TimedWord, Timeline, build_timeline


@pytest.fixture(scope="module")
def lib() -> pl.Library:
    return pl.load_library()


def word_lines(spec: list[tuple[float, str]], gap: float = 0.05, word_s: float = 0.3) -> list[dict]:
    """Lines from (start time, text); each word lasts word_s with small gaps."""
    lines = []
    for n, (start, text) in enumerate(spec, 1):
        words, clock = [], start
        for token in text.split():
            length = 2.0 if pl._is_marker(token) else word_s
            words.append({"word": token, "start": round(clock, 3), "end": round(clock + length, 3)})
            clock += length + gap
        lines.append({"n": n, "start": start, "end": words[-1]["end"], "text": text, "words": words})
    return lines


def clip_for(lines: list[dict], first: int, last: int, **extra) -> dict:
    by_n = {line["n"]: line for line in lines}
    clip = {
        "candidate_id": "c01",
        "start_line": first,
        "end_line": last,
        "start_s": by_n[first]["words"][0]["start"],
        "end_s": by_n[last]["words"][-1]["end"],
        "drop_lines": [],
        "drop_ranges_s": [],
        "cold_open_s": None,
        "cold_open": None,
        "ending": "payoff",
        "hook_card": "A hook card in our words",
        "keep_hook_card": False,
        "annotations": [],
        "layout": "center_crop",
        "caption_style": "bold_pop",
        "emphasis_words": [],
        "punch_in_lines": [],
        "title": "A test title",
        "caption": "A caption written by us.",
        "hashtags": ["#test", "#clips", "#render"],
    }
    clip.update(extra)
    return clip


def defaults_for(lib, format_id="multi_speaker_seated", genre_id="business_money"):
    return pl.resolve_edit_defaults(lib, format_id, genre_id)


LINES = word_lines(
    [
        (10.0, "We lost forty lakh rupees in one month."),
        (14.0, "And it was our best month ever."),  # a 1.2 s pause before this line
        (18.0, "Profit is an opinion and cash is a fact."),
        (24.0, "Next topic starts here."),
    ]
)


# ---------------------------------------------------------------- timeline


def test_timeline_trims_pauses_and_keeps_words_in_order(lib):
    defaults = defaults_for(lib)  # business_money: tight trimming
    timeline = build_timeline(lib, clip_for(LINES, 1, 3), LINES, defaults)
    assert len(timeline.segments) == 3 and "trimmed" in timeline.notes[0]
    assert timeline.duration < (LINES[2]["end"] - LINES[0]["start"])
    starts = [w.start for w in timeline.words if w.line <= 3]
    assert starts == sorted(starts) and timeline.words[0].start == pytest.approx(0.06, abs=0.01)
    assert all(not w.text.startswith("Next") for w in timeline.words if w.start < timeline.duration - 0.01)


def test_timeline_without_trimming_is_one_piece_with_a_short_tail(lib):
    defaults = defaults_for(lib, "stage_talk", "comedy")  # comedy: never trim pauses
    clip = clip_for(LINES, 1, 3)
    timeline = build_timeline(lib, clip, LINES, defaults)
    assert len(timeline.segments) == 1
    tail = timeline.segments[0].src_end - clip["end_s"]
    assert 0 < tail <= lib.effects["tail_pad"]["params"]["default_s"] + 1e-6


def test_tail_never_runs_into_the_next_sentence(lib):
    lines = word_lines([(0.0, "First line ends here."), (2.0, "Second line starts fast.")], word_s=0.3)
    timeline = build_timeline(lib, clip_for(lines, 1, 1), lines, defaults_for(lib, "stage_talk", "comedy"))
    assert timeline.segments[-1].src_end < lines[1]["words"][0]["start"]


def test_dropped_lines_are_cut_out(lib):
    clip = clip_for(LINES, 1, 3, drop_lines=[2], drop_ranges_s=[[LINES[1]["start"], LINES[2]["start"]]])
    timeline = build_timeline(lib, clip, LINES, defaults_for(lib, "stage_talk", "comedy"))
    assert not any(w.line == 2 for w in timeline.words)


def test_cold_open_plays_first_and_its_words_play_twice(lib):
    tease = LINES[2]["words"]
    clip = clip_for(LINES, 1, 3, cold_open_s=[tease[0]["start"], tease[-1]["end"]], cold_open={"line": 3, "words": "x"})
    timeline = build_timeline(lib, clip, LINES, defaults_for(lib, "stage_talk", "comedy"))
    assert timeline.segments[0].kind == "cold_open"
    assert timeline.words[0].text == "Profit"
    assert sum(1 for w in timeline.words if w.text == "Profit") == 2
    first, main = timeline.first_play(3), timeline.main_play(3)
    assert first < 0.1 and main[0] > timeline.segments[0].out_end - 0.01


def test_reaction_hold_keeps_the_laugh(lib):
    lines = word_lines([(0.0, "That is the punchline. [laughter]"), (5.0, "Next bit.")])
    clip = clip_for(lines, 1, 1, ending="reaction_hold")
    clip["end_s"] = lines[0]["words"][3]["end"]  # the clip's last spoken word, before the laugh
    timeline = build_timeline(lib, clip, lines, defaults_for(lib, "stage_talk", "comedy"))
    laugh = lines[0]["words"][4]
    assert timeline.segments[-1].src_end == pytest.approx(laugh["end"], abs=0.01)


# ---------------------------------------------------------------- captions


def test_ass_colours_and_text_safety():
    assert cap.ass_color("FDE047") == "&H0047E0FD"
    assert cap.ass_color("000000B3") == "&H4C000000"
    assert cap.ass_text("a{b}\\c") == "a(b)/c"
    assert cap.ass_time(3725.456) == "1:02:05.46"


def test_chunks_follow_the_style(lib):
    words = [TimedWord(t, i * 0.4, i * 0.4 + 0.3, 1, False) for i, t in enumerate(["one", "two", "three", "four", "five", "six", "seven."])]
    bold = cap.chunk_words(words, lib.caption_styles["bold_pop"])
    assert all(len(chunk) <= 3 for chunk in bold)
    calm = cap.chunk_words(words, lib.caption_styles["clean_karaoke"])
    assert len(calm) < len(bold)


def test_word_reveal_hides_words_not_yet_spoken(lib):
    look = cap.caption_look(lib, "punchline_reveal", {})
    words = [TimedWord(t, i * 0.4, i * 0.4 + 0.3, 1, False) for i, t in enumerate(["never", "tell", "him"])]
    events = cap.caption_events(look, words, [], None)
    assert "\\alpha&HFF&" in events[0] and "\\alpha&HFF&" not in events[-1]


def test_emphasis_and_active_word_colours(lib):
    look = cap.caption_look(lib, "bold_pop", {"caption_highlight_color": "112233", "emphasis_color": "445566"})
    words = [TimedWord(t, i * 0.4, i * 0.4 + 0.3, 1, False) for i, t in enumerate(["cash", "is", "king"])]
    events = cap.caption_events(look, words, ["king"], None)
    assert cap.ass_color("332211") not in "".join(events)
    assert cap.ass_color("112233") in events[0] and cap.ass_color("445566") in events[-1]
    assert "CASH" in events[0]  # bold_pop is upper case


def test_hook_card_and_annotations(lib):
    timeline = build_timeline(lib, clip_for(LINES, 1, 3), LINES, defaults_for(lib, "stage_talk", "comedy"))
    notes = [
        {"line": 1, "text": "Founder, Kettle & Clay", "kind": "who"},
        {"line": 2, "text": "Best month ever", "kind": "context"},
        {"line": 3, "text": "$450 million", "kind": "number"},
    ]
    clip = clip_for(LINES, 1, 3, annotations=notes)
    defaults = defaults_for(lib)
    defaults = {**defaults, "hook": {**defaults["hook"], "type": "box_center", "seconds": 3}}  # a box hook card for 3 s
    ass, _notes = cap.build_ass(lib, clip, timeline, defaults, defaults["caption_style"])
    dialogue = [line for line in ass.splitlines() if line.startswith("Dialogue")]
    hook = next(line for line in dialogue if ",Hook," in line)
    assert hook.split(",")[2] == "0:00:03.00"
    assert not any("Founder" in line for line in dialogue)  # a name tag under the hook card is held back, then too short
    lower = next(line for line in dialogue if ",Note," in line and "\\an2" in line)  # lower third above the captions
    assert "Best month" in lower
    later = cap.build_ass(lib, clip_for(LINES, 1, 3, annotations=[{**notes[0], "line": 2}]), timeline, defaults, defaults["caption_style"])[
        0
    ]
    who = next(line for line in later.splitlines() if ",Note," in line and "\\an6" in line)  # name tag beside the head
    assert "Founder" in who and not any(  # and no caption while it shows
        ",Caption," in line
        and cap._parse_time(line.split(",")[1]) < cap._parse_time(who.split(",")[2])
        and cap._parse_time(line.split(",")[2]) > cap._parse_time(who.split(",")[1])
        for line in later.splitlines()
    )
    bottom = int(lower.split("\\pos(540,")[1].split(")")[0])
    style = lib.caption_styles[defaults["caption_style"]]
    assert 1000 < bottom < 1920 - style["margin_v_px"] - style["max_lines"] * style["size_px"] * 1.2
    assert any(",Callout," in line and "$450 million" in line for line in dialogue)  # the number as a big callout
    kept = cap.build_ass(lib, {**clip, "keep_hook_card": True}, timeline, defaults, defaults["caption_style"])[0]
    assert cap.ass_time(timeline.duration) in next(x for x in kept.splitlines() if ",Hook," in x and x.startswith("Dialogue"))
    no_caps = cap.build_ass(lib, clip, timeline, defaults, pl.NO_CAPTIONS)[0]
    assert ",Caption," not in no_caps


def test_fonts_fall_back_to_macos_and_devanagari_switches_font(lib, tmp_path):
    font = cap.resolve_font("Montserrat ExtraBold", tmp_path)
    assert (font.name, font.substituted_for) == ("Arial Black", "Montserrat ExtraBold")
    (tmp_path / "Montserrat-ExtraBold.ttf").write_bytes(b"")
    assert cap.resolve_font("Montserrat ExtraBold", tmp_path).substituted_for is None
    look = cap.caption_look(lib, "story_serif", {})
    events = cap.caption_events(look, [TimedWord("क्रोध", 0, 0.4, 1, False)], [], None)
    assert "\\fnKohinoor Devanagari" in events[0]


# ---------------------------------------------------------------- reframing


def test_camera_ignores_small_moves_and_follows_big_ones():
    src_w, crop_w = 1920, 608
    jitter = [(i * 0.25, 960 + (8 if i % 2 else -8), i == 0) for i in range(12)]
    path = reframe.smooth_path(jitter, src_w, crop_w, 0.6, 8)
    assert len({x for _, x in path}) == 1  # dead zone: perfectly still

    move = [(i * 0.25, 960.0 if i < 4 else 1260.0, i == 0) for i in range(16)]
    xs = [x for _, x in reframe.smooth_path(move, src_w, crop_w, 0.6, 8)]
    assert xs[0] < xs[5] < xs[-1] and xs[4] - xs[3] < 300  # glides, does not jump

    cut = [(i * 0.25, 300.0 if i < 4 else 1600.0, i in (0, 4)) for i in range(8)]
    xs = [x for _, x in reframe.smooth_path(cut, src_w, crop_w, 0.6, 8)]
    assert xs[4] - xs[3] > 900  # a cut: jump straight there
    assert min(xs) >= 0 and max(xs) <= src_w - crop_w


def test_main_face_prefers_continuity():
    faces = [reframe.Face(0.2, 0.5, 0.10, 0.2), reframe.Face(0.8, 0.5, 0.11, 0.2)]
    assert reframe.choose_face(faces, None).cx == 0.8  # biggest first
    assert reframe.choose_face(faces, 0.25).cx == 0.2  # then stay on the same person
    assert reframe.choose_face([], 0.5) is None


def test_sendcmd_and_crop_box():
    path = reframe.CropPath(608, 1080, [(0.0, 656), (1.5, 700)], 0.9, "test")
    assert reframe.sendcmd_text(path) == "0.000 crop@track x 656;\n1.500 crop@track x 700;\n"
    assert render.crop_box(1920, 1080) == (608, 1080)
    assert render.crop_box(1080, 1920) == (1080, 1920)


# ---------------------------------------------------------------- render plumbing


def test_layout_fallbacks(lib):
    assert render.choose_layout(lib, "face_track", False)[0] == "face_track"
    assert render.choose_layout(lib, "speaker_follow", False)[0] == "face_track"
    assert render.choose_layout(lib, "split_stack", False)[0] == "face_track"
    assert render.choose_layout(lib, "facecam_stack", False)[0] == "blur_pad"
    assert render.choose_layout(lib, "zoom_pan", False)[0] == "center_crop"
    assert render.choose_layout(lib, "action_crop", False)[0] == "face_track"  # follows a face if one appears
    assert render.choose_layout(lib, "face_track", True)[0] == "native_vertical"


def test_filtergraph_has_every_stage(lib):
    timeline = build_timeline(lib, clip_for(LINES, 1, 3), LINES, defaults_for(lib))
    info = {"width": 1920, "height": 1080, "fps": 30, "duration": 60, "has_audio": True}
    punch = render.punch_filter([(1.0, 2.0)], 1.15)
    graph = render.build_filtergraph(timeline, 9.0, "center_crop", info, 30, True, None, punch, True)
    for part in (f"concat=n={len(timeline.segments)}:v=1:a=1", "crop=608:1080", "between(t,1.000,2.000)", "subtitles=", "loudnorm=I=-14"):
        assert part in graph
    blur = render.build_filtergraph(timeline, 9.0, "blur_pad", info, 30, False, None, "", True)
    assert "overlay=(W-w)/2:(H-h)/2" in blur and "[1:a]loudnorm" in blur and "[0:a]" not in blur


def test_unapproved_sources_are_never_rendered(lib, tmp_path):
    with pytest.raises(PermissionError):
        render.render_clip(
            lib, tmp_path / "x.mp4", {"rights_status": "pending"}, clip_for(LINES, 1, 3), LINES, "generic", "general", tmp_path
        )


def _has_libass() -> bool:
    try:
        out = subprocess.run([reframe.ffmpeg_path(), "-hide_banner", "-filters"], capture_output=True, text=True, check=True).stdout
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False
    return " subtitles " in out


@pytest.mark.skipif(not _has_libass(), reason="needs an ffmpeg with libass (brew install ffmpeg-full)")
def test_end_to_end_render(lib, tmp_path):
    source = tmp_path / "source.mp4"
    subprocess.run(
        [reframe.ffmpeg_path(), "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=1280x720:rate=30",
         "-f", "lavfi", "-i", "sine=frequency=330:sample_rate=48000", "-t", "30", "-c:v", "libx264", "-preset", "ultrafast",
         "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", str(source)],
        check=True,
    )  # fmt: skip
    clip = clip_for(LINES, 1, 3, punch_in_lines=[3], annotations=[{"line": 3, "text": "Cash beats profit", "kind": "context"}])
    meta = {"title": "Test", "creator": "Tester", "url": "https://example.org/t", "rights_status": "approved", "license_type": "cc-by"}
    report = render.render_clip(
        lib, source, meta, clip, LINES, "multi_speaker_seated", "business_money", tmp_path / "out", "business_podcasts"
    )
    assert report["problems"] == [] and report["approval_status"] == "pending"
    assert report["output"]["width"] == 1080 and report["output"]["height"] == 1920
    for name in ("clip.mp4", "cover.jpg", "post.json", "edit.json", "captions.ass"):
        assert (tmp_path / "out" / name).exists()
    post = json.loads(Path(tmp_path / "out" / "post.json").read_text())
    assert post["hashtags"][0] == "#businesspodcast" and "licensed under CC BY" in post["instagram"]["caption"]


def test_one_frame_faces_are_ignored_and_camera_recentres():
    raw = [(0.0, 400.0, True), (0.25, 410.0, False), (0.5, None, False), (0.75, 1500.0, False), (1.0, None, False)]
    confirmed = reframe.confirm_faces(raw, 1920)
    assert [cx for _, cx, _ in confirmed] == [400.0, 410.0, None, None, None]
    samples = [(i * 0.25, 400.0 if i < 4 else None, i == 0) for i in range(20)]
    xs = [x for _, x in reframe.smooth_path(samples, 1920, 608, 0.6, 8)]
    assert xs[0] == xs[4]  # holds briefly when the face goes
    assert abs(xs[-1] - (1920 - 608) / 2) <= 0.08 * 608  # then drifts back to the centre (within the dead zone)


def test_links_are_read_directly(monkeypatch):
    assert reframe.is_url("https://example.org/v.mp4") and not reframe.is_url("/tmp/v.mp4")
    assert "-reconnect" in reframe.input_args("https://example.org/v.mp4") and reframe.input_args("/tmp/v.mp4") == []


def test_captions_parse_srt_and_vtt():
    from clipper import transcript

    srt = "﻿1\n00:00:00,233 --> 00:00:03,169\nWhat is a <i>black hole</i>?\n\n2\n00:00:03,737 --> 00:00:05,305\nWe asked a scientist.\n"
    vtt = "WEBVTT\n\n00:01.000 --> 00:02.500 align:start\n{\\an8}Hello &amp; welcome\n\n00:02.500 --> 00:04.000\nHello &amp; welcome\n"
    a = transcript.parse_captions(srt)
    assert a[0] == {"start": 0.233, "end": 3.169, "text": "What is a black hole?"} and len(a) == 2
    b = transcript.parse_captions(vtt)
    assert len(b) == 1 and b[0]["text"] == "Hello & welcome" and b[0]["end"] == 4.0


def test_pipeline_refuses_unapproved_links(tmp_path):
    from clipper import pipeline

    with pytest.raises(PermissionError):
        pipeline.clip_from_link("https://example.org/v.mp4", {"rights_status": "approved", "rights_proof": ""}, "x.srt", tmp_path)
    with pytest.raises(PermissionError):
        pipeline.clip_from_link("https://example.org/v.mp4", {"rights_status": "pending", "rights_proof": "x"}, "x.srt", tmp_path)


def test_one_text_at_a_time():
    events = [
        "Dialogue: 3,0:00:00.00,0:00:02.50,Hook,,0,0,0,,{}IT'S CALLED SHADOW HUNT",
        "Dialogue: 2,0:00:01.00,0:00:05.00,Beat,,0,0,0,,{}waits for the hook",
        "Dialogue: 1,0:00:00.20,0:00:02.00,Caption,,0,0,0,,{}hidden under the hook",
        "Dialogue: 1,0:00:06.00,0:00:08.00,Caption,,0,0,0,,{}shown alone",
        "Dialogue: 0,0:00:00.00,0:00:09.00,Shape,,0,0,0,,{}bar",
    ]
    out = cap.one_text_at_a_time(events)
    assert not any("hidden under" in e for e in out) and any("shown alone" in e for e in out) and any(",Shape," in e for e in out)
    assert next(e for e in out if ",Beat," in e).startswith("Dialogue: 2,0:00:02.50,0:00:05.00")


def test_the_camera_is_locked_per_shot_on_whoever_talks():
    import numpy as np

    from clipper import reframe

    dark, bright = np.zeros((90, 160, 3), np.uint8), np.full((90, 160, 3), 200, np.uint8)
    frames = [dark, dark, dark, bright, bright]
    assert reframe.find_shots([0, 0.25, 0.5, 0.75, 1.0], frames, [True, False, False, False, False]) == [0, 3]  # a cut
    # one person nodding around x=0.30: the frame holds still on them
    nodding = [[reframe.Face(cx, 0.4, 0.2, 0.3)] for cx in (0.28, 0.31, 0.30, 0.33, 0.29)]
    assert abs(reframe.speaker_in_shot(nodding, [dark] * 5) - 0.30) < 0.02
    # two people: the one whose mouth moves is framed, not the listener
    rng = np.random.default_rng(1)
    talking = []
    for _ in range(4):
        f = np.zeros((90, 160, 3), np.uint8)
        f[36:50, 104:128] = rng.integers(0, 255, (14, 24, 3))  # the right-hand face's mouth changes every sample
        talking.append(f)
    two = [[reframe.Face(0.25, 0.4, 0.15, 0.3), reframe.Face(0.725, 0.4, 0.15, 0.3)] for _ in range(4)]
    assert abs(reframe.speaker_in_shot(two, talking) - 0.725) < 0.01
    assert reframe.speaker_in_shot([[], []], [dark, dark]) is None


def test_wide_shots_are_letterboxed_not_cropped():
    from clipper import reframe
    from clipper.timeline import Segment

    three_people = [[reframe.Face(0.15, 0.4, 0.1, 0.2), reframe.Face(0.5, 0.4, 0.1, 0.2), reframe.Face(0.85, 0.4, 0.1, 0.2)]] * 4
    one_person = [[reframe.Face(0.5, 0.4, 0.2, 0.35)]] * 4
    assert reframe.shot_is_wide(three_people, 0.32) and not reframe.shot_is_wide(one_person, 0.32)
    assert reframe.shot_is_wide([[], [], []], 0.32)  # nobody to hold on: show the whole frame
    path = reframe.CropPath(608, 1080, [(0.0, 650)], 0.5, "test", wide=[(4.0, 9.5)])
    timeline = Timeline([Segment(100.0, 112.0, 0.0, "main")], [])
    graph = render.build_filtergraph(timeline, 100.0, "face_track", {"width": 1920, "height": 1080}, 30, True, path, "", True)
    assert "pad=1080:1920" in graph and "enable='between(t,4.000,9.500)'" in graph and "crop@track=608:1080" in graph
