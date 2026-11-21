"""The judge: library consistency, prompt, scoring, gates, routing and checks."""

from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from clipper import judge as jd
from clipper import prompt_library as pl
from tests.helpers import segments_from_text

RECORDED = Path(__file__).parent / "fixtures" / "recorded"


@pytest.fixture(scope="module")
def lib():
    return pl.load_library()


@pytest.fixture(scope="module")
def judge():
    return jd.load_judge()


@pytest.fixture(scope="module")
def lines(lib):
    return pl.lines_from_segments(lib, segments_from_text("podcast_business.txt"))


@pytest.fixture(scope="module")
def candidates():
    return json.loads((RECORDED / "podcast.json").read_text())["candidates"]


@pytest.fixture()
def answer():
    return copy.deepcopy(json.loads((RECORDED / "judge_podcast.json").read_text())["answer"])


def test_judge_library_is_consistent(lib, judge):
    assert jd.validate_judge(lib, judge) == []
    for platform in jd.PLATFORMS:
        assert sum(judge.rubric["weights"][platform].values()) == 100


def test_prompt_shows_every_candidate_and_the_rubric(lib, judge, lines, candidates):
    source = {"title": "Second Shift", "rights_status": "approved", "license_type": "cc-by", "duration_seconds": 900}
    prompt = jd.build_judge(lib, judge, "multi_speaker_seated", "business_money", source, lines, candidates, niche_id="business_podcasts")
    for cand in candidates:
        assert f"Candidate {cand['id']}" in prompt.user
    for key in judge.score_keys:
        assert f"`{key}`" in prompt.system
    assert "claim_over_60" in prompt.system and "buy or sell" in prompt.system  # gates and the finance lens
    assert "{{" not in prompt.system + prompt.user
    with pytest.raises(PermissionError):
        jd.build_judge(lib, judge, "multi_speaker_seated", "business_money", {**source, "rights_status": "pending"}, lines, candidates)


def test_recorded_answer_passes_and_ranks(lib, judge, lines, candidates, answer):
    result = jd.check_judge(lib, judge, answer, lines, candidates, 5)
    assert result["errors"] == []
    assert [w["id"] for w in result["winners"]] == answer["ranking"]
    first = result["winners"][0]
    assert first["judge"]["rank"] == 1 and first["start_line"] == answer["candidates"][0]["start_line"]
    for card in result["cards"].values():
        assert set(card["totals"]) == {"youtube", "instagram"} and card["route"]
    notes = jd.for_final_pick(result["winners"])
    assert "rank 1 of" in notes[0]["judge_note"]
    blocks = pl._candidate_blocks(lines, notes)
    assert "Judge: rank 1" in blocks


def test_totals_use_weights_and_length_fit(judge):
    scores = {**dict.fromkeys(judge.score_keys, 10), "added_value": 8}  # 8 is the most without a voiceover
    short = jd.platform_totals(judge, scores, 30)
    weights = judge.rubric["weights"]
    assert short == {p: 100 - weights[p]["added_value"] * 0.2 for p in jd.PLATFORMS}
    long = jd.platform_totals(judge, scores, 120)  # YouTube's length fit drops past 60 s; Instagram's does not
    assert long["youtube"] < short["youtube"] and long["instagram"] == short["instagram"]
    assert jd.platform_totals(judge, {**scores, "added_value": 10}, 30) == short  # capped at 8


def test_gates_block_platforms_and_reject(lib, judge, lines, candidates, answer):
    entry = answer["candidates"][0]
    entry["gates"] = ["not_recommendable_instagram"]
    result = jd.check_judge(lib, judge, answer, lines, candidates, 5)
    card = result["cards"][entry["candidate_id"]]
    assert card["route"] == ["youtube"] and card["blocked"] == ["instagram"]
    entry["gates"] = ["needs_context"]
    result = jd.check_judge(lib, judge, answer, lines, candidates, 5)
    assert entry["candidate_id"] not in [w["id"] for w in result["winners"]]
    assert any("blocked on both" in w for w in result["warnings"])


def test_claim_risk_over_a_minute_blocks_youtube(lib, judge, lines, candidates, answer):
    entry = next(e for e in answer["candidates"] if e["candidate_id"] == "c01")
    entry["claim_risk"] = True
    entry["start_line"], entry["end_line"] = 12, 33  # widen past 60 s
    cand = next(c for c in candidates if c["id"] == "c01")
    wide = [{**c, "ctx_start": 1, "ctx_end": 60} if c is cand else c for c in candidates]
    entry["first_line"] = " ".join(pl.tokens(lines[11]["text"])[:4])
    result = jd.check_judge(lib, judge, answer, lines, wide, 5)
    card = result["cards"]["c01"]
    assert card["seconds"] > 60 and "claim_over_60" in card["gates"] and "youtube" not in card["route"]


def test_broken_answers_get_usable_errors(lib, judge, lines, candidates, answer):
    missing = copy.deepcopy(answer)
    missing["candidates"] = missing["candidates"][1:]
    assert any("at least" in e for e in jd.check_judge(lib, judge, missing, lines, candidates, 5)["errors"])
    invented = copy.deepcopy(answer)
    invented["candidates"][0]["first_line"] = "the moon landing was filmed in my garage"
    assert any("copied exactly" in e for e in jd.check_judge(lib, judge, invented, lines, candidates, 5)["errors"])
    wrong_rank = copy.deepcopy(answer)
    wrong_rank["candidates"][0]["verdict"] = "reject"
    wrong_rank["candidates"][0]["failure"] = "weak_moment"
    errors = jd.check_judge(lib, judge, wrong_rank, lines, candidates, 5)["errors"]
    assert any("judged 'reject'" in e for e in errors)
    no_code = copy.deepcopy(wrong_rank)
    no_code["candidates"][0]["failure"] = None
    assert any("failure code" in e for e in jd.check_judge(lib, judge, no_code, lines, candidates, 5)["errors"])


def test_low_totals_and_overlaps_are_dropped(lib, judge, lines, candidates, answer):
    weak = answer["candidates"][-1]
    weak["scores"] = dict.fromkeys(judge.score_keys, 3)
    result = jd.check_judge(lib, judge, answer, lines, candidates, 5)
    assert weak["candidate_id"] not in [w["id"] for w in result["winners"]]
    assert any("under the bar" in w for w in result["warnings"])
