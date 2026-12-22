"""Tests for the offline SAT route and panel checker."""

import json
import shutil
from pathlib import Path

import pytest
from sat_route_checks import check_routes


def test_sat2_panel_and_four_paths_in_temporary_review_copy(tmp_path: Path) -> None:
    source = Path("/home/june/.cache/ratings.cni6lfzt/panel.json")
    if not source.is_file():
        pytest.skip("local SAT-2 panel sample is unavailable")
    review = tmp_path / "sat-2"
    review.mkdir()
    shutil.copyfile(source, review / "panel.json")
    result = check_routes("sat-2", reviews=review)
    assert set(result["paths"]) == {"ll", "lu", "ul", "uu"}
    assert all(
        (p["presented"], p["scored"], p["pretest"], p["minutes"]) == (98, 90, 8, 134)
        for p in result["paths"].values()
    )
    assert len(result["bands"]) == 147


def test_rejects_bad_vote_and_stale_hash(tmp_path: Path) -> None:
    source = Path("/home/june/.cache/ratings.cni6lfzt/panel.json")
    if not source.is_file():
        pytest.skip("local SAT-2 panel sample is unavailable")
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
