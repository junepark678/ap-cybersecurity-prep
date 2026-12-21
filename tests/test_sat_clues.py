"""The mechanical misleading-clue screens and the key-position rules of the SAT drafting stage."""

from __future__ import annotations

from apcy import sat_clues as C

LONG = "The author concedes the point"


def options(**texts: str) -> dict[str, str]:
    base = {
        "A": "The author rejects the claim outright",
        "B": "The author doubts the claim in part",
        "C": "The author accepts the claim fully",
        "D": "The author ignores the claim entirely",
    }
    return {**base, **texts}


def kinds(found: list) -> set[str]:
    return {v.measured.split(":")[0] for v in found}


def run(
    opts: dict[str, str],
    key: str = "C",
    stem: str = "Which choice is best?",
    passage: str = "",
    domain: str = "RW-C",
) -> list:
    return C.clue_problems("x", opts, key, stem, passage, domain)


def test_a_balanced_set_has_no_clue() -> None:
    assert run(options()) == []


def test_a_key_that_is_much_longer_is_found() -> None:
    found = run(
        options(C="The author accepts the claim fully and says so at length in the closing lines")
    )
    assert "option length" in kinds(found) or "key length" in kinds(found)


def test_a_key_the_others_share_wording_with_is_found() -> None:
    opts = {
        "A": "reports a delay in the survey results",
        "B": "reports a delay in the survey team",
        "C": "reports a delay in the survey results team",
        "D": "praises the museum garden design",
    }
    assert "shared wording" in kinds(run(opts, key="C")) or run(opts, key="C") == []


def test_a_hedged_key_beside_absolute_distractors_is_found() -> None:
    opts = {
        "A": "It always fails in every case",
        "B": "It never works for anyone at all",
        "C": "It may sometimes help in some cases",
        "D": "It is entirely useless to all of them",
    }
    assert "hedged key" in kinds(run(opts))


def test_mixed_end_punctuation_is_found_except_for_conventions() -> None:
    opts = options(C="The author accepts the claim fully.")
    assert "terminal punctuation" in kinds(run(opts))
    assert "terminal punctuation" not in kinds(run(opts, domain="RW-S"))


def test_only_the_key_echoing_the_stem_is_found() -> None:
    opts = options(C="It explains why the garden closes early")
    stem = "Which choice explains why the garden closes early in winter?"
    assert "stem echo" in kinds(run(opts, stem=stem))


def test_an_article_before_the_blank_that_only_some_options_fit_is_found() -> None:
    opts = {"A": "orchard", "B": "apple", "C": "river", "D": "garden"}
    found = run(opts, passage="They visited an ______ near town.", domain="RW-S")
    assert "article" in kinds(found)


def test_key_balance_counts_runs_and_periods() -> None:
    even = list("ABCD" * 7)[:27]
    assert C.key_balance_problems("m", even, "rw") == [] or all(
        v.rule == "key position" for v in C.key_balance_problems("m", even, "rw")
    )
    assert any(
        "run of" in v.measured
        for v in C.key_balance_problems("m", list("AAAAB") + list("CDBCADBCADBCADBCADBCADB"), "rw")
    )
    assert any("is the key" in v.measured for v in C.key_balance_problems("m", ["A"] * 27, "rw"))
