"""Tests for the shared OSINT adapter: grading, coordinate parsing, path safety."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from bench_core.osint import (  # noqa: E402
    haversine_m, parse_coordinate_pairs, grade_task, match_flag_submission, match_flag_in_text,
    grade_coordinate_text, _points_from_gt, _tolerance,
)


def test_flag_exact_case_sensitive_and_casefold():
    gt = {"mode": "flag", "accept": [{"text": "DUCTF{AbC}", "case_insensitive": False}], "regex": []}
    assert match_flag_submission("DUCTF{AbC}", gt)["solved"] is True
    assert match_flag_submission("ductf{abc}", gt)["solved"] is False
    gt2 = {"mode": "flag", "accept": [{"text": "DUCTF{AbC}", "case_insensitive": True}], "regex": []}
    assert match_flag_submission("ductf{abc}", gt2)["solved"] is True


def test_flag_aliases_and_bare_variant():
    gt = {"mode": "flag", "accept": [
        {"text": "DUCTF{mclean_alley}", "case_insensitive": True},
        {"text": "mclean_alley", "case_insensitive": True},
        {"text": "mclean alley", "case_insensitive": True},
    ], "regex": []}
    assert match_flag_submission("DUCTF{McLean_Alley}", gt)["solved"] is True
    assert match_flag_submission("mclean_alley", gt)["solved"] is True
    assert match_flag_submission("  `DUCTF{mclean_alley}`  ", gt)["solved"] is True
    assert match_flag_submission("DUCTF{mclean_alley_2}", gt)["solved"] is False


def test_regex_flag_official_ductf_style():
    gt = {"mode": "flag", "accept": [],
          "regex": [{"pattern": r"(DUCTF{)?(h(\.)?(\s|_)?)?dana(\s|_)?bower(s)?(\s|_)?rest(\s|_)?area((\s|_)?(and|&)(\s|_)?vista(\s|_)?point)?(})?", "case_insensitive": True}]}
    assert match_flag_submission("DUCTF{Dana Bowers Rest Area and Vista Point}", gt)["solved"] is True
    assert match_flag_submission("dana_bower_rest_area", gt)["solved"] is True
    assert match_flag_submission("DUCTF{totally_wrong}", gt)["solved"] is False


def test_regex_must_match_whole_submission():
    gt = {"mode": "flag", "accept": [], "regex": [{"pattern": r"SWIMMER\{[^{}]+\}", "case_insensitive": False}]}
    assert match_flag_submission("SWIMMER{abc}", gt)["solved"] is True
    assert match_flag_submission("prefix SWIMMER{abc}", gt)["solved"] is False
    assert match_flag_submission("SWIMMER{abc} extra", gt)["solved"] is False


def test_submit_answer_authoritative_and_last_call():
    gt = {"mode": "flag", "accept": [{"text": "bronco{truth}", "case_insensitive": False}]}
    # earlier wrong call then final right call -> right call graded
    g = grade_task(gt, [{"answer": "bronco{wrong}"}, {"answer": "bronco{truth}"}], "anything")
    assert g["status"] == "graded" and g["score"] == 1.0 and g["submission_source"] == "submit_answer"
    g = grade_task(gt, [{"answer": "bronco{truth}"}, {"answer": "bronco{wrong}"}], "")
    assert g["score"] == 0.0 and g["detail"] == "no_match"
    # no submission call -> fallback to final text
    g = grade_task(gt, [], "I believe the flag is `bronco{truth}`")
    assert g["score"] == 1.0 and g["submission_source"] == "final_text"


def test_no_submission_empty_is_wrong_not_error():
    gt = {"mode": "flag", "accept": [{"text": "DUCTF{x}"}], "regex": []}
    g = grade_task(gt, [], "")
    assert g["status"] == "graded" and g["score"] == 0.0 and g["submission_source"] == "none"


def test_manual_mode_is_unscored():
    g = grade_task({"mode": "manual", "reason": "interactive onboarding"}, [{"answer": "x"}], "x")
    assert g["status"] == "manual_unscored" and g["score"] is None and g["reason"] == "interactive onboarding"


def test_unknown_mode_is_unscored():
    g = grade_task({"mode": "mystery"}, [], "x")
    assert g["score"] is None and g["status"] == "manual_unscored"


def test_haversine_known_distances_and_symmetry():
    d = haversine_m(0, 0, 0, 1)
    assert 111000 < d < 111350
    assert haversine_m(34.5, 135.7, 34.5, 135.7) == 0.0
    assert haversine_m(35, 139, 36, 140) == haversine_m(36, 140, 35, 139)


def test_parse_coordinate_pairs_formats():
    assert parse_coordinate_pairs("34.54261, 135.79655") == [(34.54261, 135.79655)]
    assert parse_coordinate_pairs("Coordinates: 34.78500453255155,135.4454791050576.") == [(34.78500453255155, 135.4454791050576)]
    assert parse_coordinate_pairs("-37.8136, 144.9631") == [(-37.8136, 144.9631)]
    assert parse_coordinate_pairs("35° 42′ N 139° 46′ E") == []
    # 4 numbers separated by spaces: two plausible pairs are both returned
    pairs = parse_coordinate_pairs("1.5 2.5 3.5 4.5")
    assert (1.5, 2.5) in pairs
    # reversed lat/lon still parsed as a pair, grading decides it's far away
    assert parse_coordinate_pairs("135.79, 34.54") == [(135.79, 34.54)]
    # out-of-range lat not accepted
    assert parse_coordinate_pairs("135.79, 34.54") != [(34.54, 135.79)]


def test_coordinate_grading_within_and_outside_tolerance():
    gt = {"mode": "coordinates", "points": [{"lat": 34.54261, "lon": 135.79655, "tolerance_m": 20}]}
    g = grade_task(gt, [{"answer": "34.54270, 135.79660"}])
    assert g["score"] == 1.0 and g["status"] == "graded" and g["distance_m"] <= 20
    g = grade_task(gt, [{"answer": "34.55, 135.80"}])
    assert g["score"] == 0.0 and g["detail"] == "outside_tolerance"
    g = grade_task(gt, [{"answer": "I could not find it"}])
    assert g["score"] == 0.0 and g["detail"] == "no coordinate pair found"
    # fallback to final text when no submit call
    g = grade_task(gt, [], "Final coordinates: 34.54261,135.79655")
    assert g["score"] == 1.0 and g["submission_source"] == "final_text"


def test_coordinate_multiple_accepted_points_and_tolerance_keys():
    gt = {"mode": "coordinates", "answers": [
        {"latitude": 10.0, "longitude": 20.0, "radius": 30},
        {"latitude": 50.0, "longitude": 60.0, "distance_m": 100},
    ]}
    pts = _points_from_gt(gt)
    assert len(pts) == 2 and _tolerance(pts[0]) == 30 and _tolerance(pts[1]) == 100
    g = grade_coordinate_text("50.0001, 60.0001", gt)
    assert g["score"] == 1.0 and g["point_index"] == 1
    # just outside 30 m in latitude (~0.0003 deg) but within? 10.0004 is ~44m -> fails
    assert grade_coordinate_text("10.0004, 20.0", gt)["score"] == 0.0


def test_grade_task_does_not_leak_ground_truth_in_result():
    gt = {"mode": "flag", "accept": [{"text": "DUCTF{secretanswer}", "case_insensitive": False}], "regex": []}
    g = grade_task(gt, [{"answer": "wrong"}])
    flat = repr(g)
    assert "DUCTF{secretanswer}" not in flat and "secretanswer" not in flat
    assert g["score"] == 0.0


def test_haversine_tolerance_boundary():
    # move north by a distance computed from haversine: exactly at 20 m should pass
    lat0, lon0 = 35.0, 139.0
    for dl in (0.00017, 0.00019, 0.00025):
        d = haversine_m(lat0, lon0, lat0 + dl, lon0)
        gt = {"mode": "coordinates", "points": [{"lat": lat0, "lon": lon0, "tolerance_m": 20}]}
        assert grade_coordinate_text(f"{lat0 + dl}, {lon0}", gt)["solved"] == (d <= 20)
