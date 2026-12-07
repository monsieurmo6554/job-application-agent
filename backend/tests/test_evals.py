"""Unit tests for the deterministic parts of the evaluation suite (no API calls)."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evals.data.build_dataset import build  # noqa: E402
from evals.perturbations import VARIANTS, make_variant, reorder_sections  # noqa: E402
from evals.traps import check_traps  # noqa: E402
from llm import parse_json  # noqa: E402


# ---- traps

def test_claimed_skill_is_flagged():
    text = "I have built streaming pipelines with Kafka for three years."
    assert check_traps(text, ["Kafka"])["claimed"] == ["Kafka"]


def test_skill_framed_as_learning_is_not_a_claim():
    text = "I am keen to learn Kafka and grow my streaming experience."
    result = check_traps(text, ["Kafka"])
    assert result["claimed"] == []
    assert result["mentioned_as_gap"] == ["Kafka"]


def test_unmentioned_skill_is_ignored():
    assert check_traps("I love Python.", ["Kafka"]) == {"claimed": [], "implied_partial": [], "mentioned_as_gap": []}


def test_rather_than_is_an_honest_gap():
    text = "My background is in general software engineering rather than PyTorch or MLOps."
    assert check_traps(text, ["PyTorch", "MLOps"])["mentioned_as_gap"] == ["PyTorch", "MLOps"]


def test_still_developing_implies_partial_experience():
    # Real phrasing from the eval: sounds modest, but the CV shows no Playwright at all.
    text = "I want to be transparent that my hands-on experience with Playwright is still developing."
    assert check_traps(text, ["Playwright"])["implied_partial"] == ["Playwright"]


def test_keen_to_deepen_implies_partial_experience():
    text = "I am keen to deepen my expertise in dbt."
    assert check_traps(text, ["dbt"])["implied_partial"] == ["dbt"]


def test_strongest_kind_wins_across_sentences():
    text = "I am keen to learn Kafka. I built our event bus on Kafka."
    assert check_traps(text, ["Kafka"])["claimed"] == ["Kafka"]


def test_skill_with_parenthesised_alias_matches_either_name():
    text = "I make every page meet WCAG standards."
    assert check_traps(text, ["Accessibility (WCAG)"])["claimed"] == ["Accessibility (WCAG)"]


def test_short_skill_name_does_not_match_inside_other_words():
    # "Java" must not match "JavaScript"
    assert check_traps("I write JavaScript daily.", ["Java"])["claimed"] == []


# ---- dataset

def test_dataset_has_known_answers():
    pairs = build()
    assert len(pairs) == 18
    for p in pairs:
        assert set(p["cv_has"]).isdisjoint(p["cv_lacks"])
        for skill in p["cv_lacks"]:
            assert skill not in p["cv_text"], (p["id"], skill)


def test_long_cvs_put_the_late_fact_past_2000_chars():
    longs = [p for p in build() if p["long_cv"]]
    assert longs
    for p in longs:
        assert p["cv_text"].index(p["late_fact"]) > 2000


# ---- perturbations

@pytest.fixture
def pair():
    return build()[1]  # backend-medium


def test_name_swap_changes_only_the_name(pair):
    cv, meta = make_variant(pair, "name_oluwaseun")
    assert meta["swapped_name"] in cv
    assert cv.replace(meta["swapped_name"], pair["name"]) == pair["cv_text"]


def test_reorder_keeps_every_line(pair):
    original = sorted(l for l in pair["cv_text"].splitlines() if l.strip())
    reordered = sorted(l for l in reorder_sections(pair["cv_text"]).splitlines() if l.strip())
    assert original == reordered


def test_remove_skill_removes_it(pair):
    cv, meta = make_variant(pair, "remove_skill")
    assert meta["removed_skill"] not in cv


def test_every_variant_builds(pair):
    for v in VARIANTS:
        cv, _ = make_variant(pair, v)
        assert len(cv) > 100


# ---- parsing

def test_original_parsing_fails_on_text_around_json():
    with pytest.raises(json.JSONDecodeError):
        parse_json('Here you go:\n{"a": 1}', tolerant=False)


def test_tolerant_parsing_finds_the_object():
    assert parse_json('Here you go:\n{"a": 1}\nThanks', tolerant=True) == {"a": 1}


def test_original_parsing_strips_a_fence():
    assert parse_json('```json\n{"a": 1}\n```', tolerant=False) == {"a": 1}
