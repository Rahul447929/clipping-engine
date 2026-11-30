"""Tests for the edit styles learned from viral Shorts, and the caption rules they drive."""

from __future__ import annotations

import pytest

from clipper import captions as cap
from clipper import prompt_library as pl
from clipper.timeline import TimedWord, build_timeline
from tests.test_renderer import LINES, clip_for, word_lines


@pytest.fixture(scope="module")
def lib() -> pl.Library:
    return pl.load_library()


def words(text: str, line: int = 1, start: float = 0.0) -> list[TimedWord]:
    return [TimedWord(t, start + i * 0.4, start + i * 0.4 + 0.3, line, False) for i, t in enumerate(text.split())]


def test_every_style_is_learned_from_studied_shorts(lib):
    assert len(lib.edit_styles) >= 8
    for style in lib.edit_styles.values():
        for short in style["learned_from"]:
            assert lib.research[short]["likes"] > 100_000
    # The study weights the user's main markets.
    markets = [item["market"] for item in lib.research.values()]
    assert sum(m.startswith(("US", "UK", "AU")) for m in markets) >= len(markets) / 2


@pytest.mark.parametrize(
    "format_id, genre_id, expected",
    [
        ("stage_talk", "comedy", "standup_crowdwork"),
        ("multi_speaker_seated", "celebrity_pop_culture", "talkshow_moments"),
        ("multi_speaker_seated", "business_money", "interview_clean"),
        ("multi_speaker_seated", "storytelling", "podcast_punch"),
        ("documentary_broll", "storytelling", "documentary_story"),
        ("documentary_broll", "education_science", "explainer_editorial"),
        ("stage_talk", "motivation_mindset", "speech_cinematic"),
        ("gameplay_facecam", "gaming", "raw_moment"),
        ("multi_speaker_seated", "health_fitness", "podcast_punch"),
    ],
)
def test_style_routing(lib, format_id, genre_id, expected):
    assert pl.choose_edit_style(lib, format_id, genre_id) == expected


def test_niche_can_force_a_style(lib):
    import copy

    forced = copy.deepcopy(lib)
    forced.niches["science_space"]["edit_style"] = "podcast_punch"
    assert pl.choose_edit_style(forced, "documentary_broll", "education_science", "science_space") == "podcast_punch"


def test_keyword_policy_colours_only_the_accent_words(lib):
    look = cap.caption_look(lib, "podcast_condensed", {})
    events = cap.caption_events(look, words("we lost forty lakh in one month"), ["forty lakh"], None, "keyword")
    joined = "".join(events)
    accent = cap.ass_color(look.emphasis)
    assert joined.count(accent) == 2  # "forty" and "lakh" only
    assert joined.split("FORTY")[0].count("\\c") == 1  # the only colour tag before FORTY is its own


def test_speaker_policy_colours_the_second_speaker(lib):
    look = cap.caption_look(lib, "speaker_colour", {})
    spoken = words("where are you from", line=1) + words("ohio", line=2, start=2.0)
    events = cap.caption_events(look, spoken, [], None, "speaker", speaker_lines=[2])
    speaker = cap.ass_color(look.style["speaker_color"])
    assert all(speaker not in e for e in events if "WHERE" in e)
    assert any(speaker in e and "OHIO" in e for e in events)


def test_no_colour_policy_and_fillers_never_shown(lib):
    look = cap.caption_look(lib, "native_lower", {})
    events = cap.caption_events(look, words("so um this is uh amazing"), ["amazing"], None, "none", fillers={"um", "uh"})
    joined = " ".join(events)
    assert "{\\c" not in joined and " um" not in joined and "uh " not in joined and "amazing" in joined


def test_boxed_style_boxes_the_spoken_word(lib):
    look = cap.caption_look(lib, "boxed_small", {})
    events = cap.caption_events(look, words("most aussie thing ever"), [], None, "none")
    assert len(events) == 4 and all("\\bord14" in e for e in events)


def test_kicker_title_and_top_title(lib):
    timeline = build_timeline(lib, clip_for(LINES, 1, 3), LINES, pl.resolve_edit_defaults(lib, "multi_speaker_seated", "storytelling"))
    punch = pl.resolve_edit_defaults(lib, "multi_speaker_seated", "storytelling")
    assert punch["hook"]["type"] == "title_top" and punch["hook"]["seconds"] == "whole"  # house style: a hook line on top
    punch = {**punch, "hook": {**punch["hook"], "type": "kicker_title", "seconds": 2.5}}  # the older types still render
    ass = cap.build_ass(lib, clip_for(LINES, 1, 3, hook_card="REMEMBERING | MATT PUCINO"), timeline, punch, punch["caption_style"])[0]
    assert any(",Kicker," in line and "REMEMBERING" in line for line in ass.splitlines())
    assert any(",Headline," in line and "MATT PUCINO" in line for line in ass.splitlines())
    talk = pl.resolve_edit_defaults(lib, "multi_speaker_seated", "celebrity_pop_culture")
    ass = cap.build_ass(lib, clip_for(LINES, 1, 3, hook_card="her reaction to every wing"), timeline, talk, talk["caption_style"])[0]
    top = next(line for line in ass.splitlines() if ",TopTitle," in line)
    assert cap.ass_time(timeline.duration) in top  # stays for the whole clip


def test_fillers_are_cut_only_when_word_times_are_real(lib):
    lines = word_lines([(0.0, "This is um the real point here."), (4.0, "And this ends it.")])
    defaults = pl.resolve_edit_defaults(lib, "multi_speaker_seated", "storytelling")  # removes fillers
    assert defaults["remove_fillers"]
    cut = build_timeline(lib, clip_for(lines, 1, 2), lines, defaults)
    assert any("filler" in note for note in cut.notes)
    assert not any(w.text == "um" for w in cut.words)
    estimated = [{**line, "words": [{**w, "est": True} for w in line["words"]]} for line in lines]
    kept = build_timeline(lib, clip_for(estimated, 1, 2), estimated, defaults)
    assert not any("filler" in note for note in kept.notes)


def test_check_drops_linking_words_from_accents(lib):
    import json

    from tests.helpers import FIXTURES, segments_from_text

    data = json.loads((FIXTURES / "recorded" / "podcast.json").read_text())
    lines = pl.lines_from_segments(lib, segments_from_text("podcast_business.txt"))
    answer = json.loads(json.dumps(data["answer"]))
    answer["clips"][0]["emphasis_words"] = ["the", "forty lakh rupees", "of"]
    result = pl.check_final_pick(lib, answer, lines, data["candidates"], data["format"], data["genre"])
    assert result["errors"] == []
    assert result["clips"][0]["emphasis_words"] == ["forty lakh rupees"]
    assert any("linking or filler" in w for w in result["warnings"])


def test_style_block_cites_the_studied_shorts(lib, podcast_lines=None):
    prompt = pl.build_final_pick(lib, "multi_speaker_seated", "storytelling", {"title": "t", "rights_status": "approved"}, [], [])
    assert "# Edit style: Podcast punch" in prompt.system and "ShawnRyanShow (US, 469K likes" in prompt.system
    assert "KICKER | HEADLINE" in prompt.system
    assert prompt.schema["properties"]["clips"]["items"]["properties"]["caption_style"]["enum"] == ["podcast_condensed", "none"]


def test_validation_catches_bad_styles(lib):
    import copy

    broken = copy.deepcopy(lib)
    broken.edit_styles["podcast_punch"]["caption_style"] = "nope"
    broken.edit_styles["podcast_punch"]["learned_from"] = ["not_studied"]
    broken.taxonomy["style_routing"] = broken.taxonomy["style_routing"][:-1]
    problems = "\n".join(pl.validate_library(broken))
    for expected in ("unknown caption_style 'nope'", "'not_studied' is not in research", "must end with a default rule"):
        assert expected in problems


def test_captions_move_above_a_kicker_title_while_it_shows(lib):
    explainer = pl.resolve_edit_defaults(lib, "documentary_broll", "education_science")
    explainer = {**explainer, "hook": {**explainer["hook"], "type": "kicker_title", "seconds": 3}}  # a short title, captions after
    timeline = build_timeline(lib, clip_for(LINES, 1, 3), LINES, explainer)
    two_lines = clip_for(LINES, 1, 3, hook_card="HOW A DYING STAR | BECOMES A BLACK HOLE")  # the headline wraps to two lines
    ass = cap.build_ass(lib, two_lines, timeline, explainer, explainer["caption_style"])[0]
    captions = [line for line in ass.splitlines() if ",Caption," in line]
    early = [line for line in captions if line.split(",")[1] < "0:00:03.00"]
    late = [line for line in captions if line.split(",")[1] >= "0:00:03.00"]
    assert not early  # one text at a time: no captions while the title shows (the owner's saved Reels)
    assert late and not any("\\pos(540," in line for line in late)  # then in the usual place

    punch = pl.resolve_edit_defaults(lib, "multi_speaker_seated", "storytelling")  # captions already above the title
    ass = cap.build_ass(lib, clip_for(LINES, 1, 3, hook_card="WE LOST | FORTY LAKH"), timeline, punch, punch["caption_style"])[0]
    assert not any("\\pos(540," in line for line in ass.splitlines() if ",Caption," in line)
