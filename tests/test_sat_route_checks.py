"""Tests for the offline SAT route and panel checker."""

import json
from fractions import Fraction
from pathlib import Path

import pytest
from sat_route_checks import check_routes

BASE = Path("reviews/sat/sat-2")


@pytest.mark.parametrize("form", ["sat-2", "sat-3", "sat-4", "sat-5"])
def test_panel_and_four_paths(form: str) -> None:
    result = check_routes(form, reviews=BASE.parent / form)
    assert set(result["paths"]) == {"ll", "lu", "ul", "uu"}
    assert all(
        (p["presented"], p["scored"], p["pretest"], p["minutes"]) == (98, 90, 8, 134)
        for p in result["paths"].values()
    )
    assert len(result["bands"]) == 147


def test_rejects_bad_vote_and_stale_hash(tmp_path: Path) -> None:
    source = BASE / "panel.json"
    review = tmp_path / "sat-2"
    review.mkdir()
    panel = json.loads(source.read_text())
    first = next(iter(panel))
    panel[first]["votes"][0][0] = True
    (review / "panel.json").write_text(json.dumps(panel))
    with pytest.raises(ValueError, match="vote must be integer"):
        check_routes("sat-2", reviews=review)
    panel[first]["votes"][0][0] = 1
    panel[first]["hash"] = "stale"
    (review / "panel.json").write_text(json.dumps(panel))
    with pytest.raises(ValueError, match="stale hash"):
        check_routes("sat-2", reviews=review)


def test_equal_reviewer_means_are_valid_but_equal_branch_means_are_not(tmp_path: Path) -> None:
    panel = json.loads((BASE / "panel.json").read_text())
    for item, record in panel.items():
        score = 1 if "lower" in item else 3 if "upper" in item else 2
        record["votes"] = [[score, "test"] for _ in range(3)]
    target = tmp_path / "panel.json"
    target.write_text(json.dumps(panel))
    result = check_routes("sat-2", reviews=tmp_path)
    assert result["modules"]["r2-upper"]["scored"]["mean"] == Fraction(3)
    for item, record in panel.items():
        if "m2-upper" in item:
            record["votes"] = [[1, "test"], [2, "test"], [2, "test"]]
    target.write_text(json.dumps(panel))
    with pytest.raises(ValueError, match="m presented separation failed"):
        check_routes("sat-2", reviews=tmp_path)
