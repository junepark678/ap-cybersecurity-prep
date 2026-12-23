"""Focused contracts for the supplemental SAT pair evidence."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from apcy.dupes.sat_screen import screen
from apcy.dupes.sat_screen_text import tokenize
from apcy.sat_evidence import inventory_hash
from apcy.sat_items import item_hash

A = "sat-1-r2-lower-q10"
B = "sat-1-r2-upper-q10"
C = "sat-2-r1-q01"


def paragraph(text: str) -> dict:
    return {"type": "paragraph", "text": text}


def item(ident: str, prompt: str, *, options: list[str] | None = None, **fields) -> dict:
    form, module, number = ident[:5], ident[6:-4], int(ident[-2:])
    return {
        "schema_version": 1,
        "revision": 1,
        "form": form,
        "id": ident,
        "slot": {
            "number": number,
            "module": module,
            "domain": "RW-I",
            "skill": "RW-I-03",
            "difficulty": "easy",
            "pretest": ident == A,
            "format": "choice-4" if options else "spr",
            "stimulus": {"kind": "none", "graphic": "none"},
            "seconds": 75,
        },
        "provenance": {
            "author": {"model": "test", "family": "test"},
            "original": True,
            "statement": "This text was invented only for the screening regression test.",
        },
        "fingerprint": {
            "task_shape": f"shape-{ident}",
            "concept": f"concept-{ident}",
            "evidence_kind": f"kind-{ident}",
            "direction": f"direction-{ident}",
        },
        "stem": [paragraph(prompt)],
        "key": "A" if options else ["7"],
        "rationale": [paragraph("That is correct.")],
        "distractors": [
            {"value": str(n), "error": "test", "note": "This distractor has no significance."}
            for n in (1, 2)
        ],
        **({"options": dict(zip("ABCD", options, strict=True))} if options else {}),
        **fields,
    }


def audit(tmp_path: Path, *items: dict, registry: dict | None = None) -> dict:
    root = tmp_path / "items"
    for record in items:
        folder = root / record["form"]
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{record['id']}.yaml").write_text(yaml.safe_dump(record), encoding="utf-8")
    registry_file = tmp_path / "registry.yaml"
    if registry is not None:
        registry_file.write_text(yaml.safe_dump(registry), encoding="utf-8")
    return screen(root, registry_file)


def rows(report: dict, rule: str) -> dict[tuple[str, ...], dict]:
    return {tuple(row["items"]): row for row in report["rows"] if row["rule"] == rule}


@pytest.mark.parametrize(
    ("shorter", "longer", "expected", "blocks"),
    [(4, 6, None, False), (5, 6, 500_000, False), (6, 7, 666_666, False), (11, 14, 700_000, True)],
)
def test_exact_jaccard_and_thresholds(
    tmp_path: Path, shorter: int, longer: int, expected: int | None, blocks: bool
) -> None:
    words = "map reed juniper quartz basalt clay ridge pond brook flint fen dam shoal rock".split()
    report = audit(tmp_path, item(B, " ".join(words[:longer])), item(A, " ".join(words[:shorter])))
    hits = rows(report, "prompt-similarity")
    assert not rows(report, "stimulus-similarity")
    if expected is None:
        assert not hits
    else:
        row = hits[A, B]
        assert row["score_ppm"] == expected
        assert row["evidence"] == {
            "stream": "literal",
            "view": "prompt",
            "shared_shingles": shorter - 4,
            "union_shingles": longer - 4,
            "blocking_threshold_met": blocks,
        }


def test_views_are_nonempty_corresponding_and_keep_short_text(tmp_path: Path) -> None:
    report = audit(
        tmp_path,
        item(A, "Find north.", passage={"kind": "text", "paragraphs": ["Silver moss"]}),
        item(B, "Silver moss"),
        item(C, "Ｓｉｌｖｅｒ   moss"),
    )
    assert not rows(report, "stimulus-similarity")
    assert set(rows(report, "prompt-similarity")) == {(B, C)}
    assert set(rows(report, "stem-identical")) == {(B, C)}
    assert report["pair_count"] == 3


def test_masked_stimulus_and_prompt_preserve_formula_structure(tmp_path: Path) -> None:
    def make(ident: str, setting: str, expression: str) -> dict:
        return item(
            ident,
            rf"Inspect \({expression}\).",
            passage={"kind": "text", "paragraphs": [f"Map traces from {setting}."]},
        )

    report = audit(
        tmp_path,
        make(A, "Juniper Wood", r"x^{2} − 1.5 \le 5"),
        make(B, "Larch Forest", r"t^{3} - 2.5 ≤ 8"),
        make(C, "Larch Forest", r"t^{3} + 2.5 ≥ 8"),
        registry={"namespaces": {"sat-1": {"settings": ["Larch Forest", "Juniper Wood"]}}},
    )
    for rule in ("stimulus-similarity", "prompt-similarity"):
        row = rows(report, rule)[A, B]
        assert row["score_ppm"] == 1_000_000
        assert row["evidence"]["stream"] == "masked"
    assert set(rows(report, "math-template")) == {(A, B)}
    assert not rows(report, "stem-identical")
    literal = tokenize(r"Ａ \(x^{2} − 3.75 \ge 0\)", None).literal
    assert literal == ("a", "x", "^", "{", "2", "}", "-", "3.75", "≥", "0")
    assert tokenize("Area m²", None).literal != tokenize("Area m2", None).literal


def test_conventions_and_option_collapse(tmp_path: Path) -> None:
    a = item(A, "Save, now.", options=["near 1", "near 2", "near 3", "near 4"])
    b = item(B, "Save now.", options=["near 5", "near 6", "near 7", "near 8"])
    c = item(C, "Save well.", options=["near 2", "near 4", "near 1", "near 3"])
    report = audit(tmp_path, a, b, c)
    assert not rows(report, "stem-identical")
    assert (A, B) not in rows(report, "prompt-similarity")
    assert set(rows(report, "option-multiset")) == {(A, C)}
    assert rows(report, "option-multiset")[A, C]["evidence"]["stream"] == "literal"
    assert rows(report, "prompt-similarity")[A, C]["evidence"]["view"] == "full"

    # One collapsed option list is enough to fall back, even if three options
    # in the other list still have the same masked text.
    b["options"]["D"] = "far 8"
    second = audit(tmp_path, a, b, c)
    assert (A, B) not in rows(second, "prompt-similarity")


def test_option_multiplicity_and_same_skill_fingerprints(tmp_path: Path) -> None:
    a = item(A, "Ridge", options=["Maple", "Maple", "Pine", "Fir"])
    b = item(B, "Outcrop", options=["Pine", "Pine", "Maple", "Fir"])
    c = item(C, "Brook", options=["Maple", "Fir", "Maple", "Pine"])
    b["fingerprint"] = {**a["fingerprint"], "concept": "different"}
    c["fingerprint"] = a["fingerprint"]
    c["slot"]["skill"] = "RW-I-01"
    report = audit(tmp_path, c, a, b)
    assert set(rows(report, "option-multiset")) == {(A, C)}
    fp = rows(report, "fingerprint-match")
    assert set(fp) == {(A, B)}
    assert fp[A, B]["evidence"]["equal_fields"] == ["task_shape", "evidence_kind", "direction"]
    assert fp[A, B]["score_ppm"] is None

    c["slot"]["skill"] = "RW-I-03"
    fp = rows(audit(tmp_path, c, a, b), "fingerprint-match")
    assert len(fp[A, C]["evidence"]["equal_fields"]) == 4


def test_leaks_are_directional_and_include_visible_and_accessible_text(tmp_path: Path) -> None:
    a = item(
        A,
        "Check the graph.",
        passage={
            "kind": "paired-text",
            "texts": [
                {"label": "Text 1", "paragraphs": ["A lake in winter."]},
                {"label": "Text 2", "paragraphs": ["A ridge in spring."]},
            ],
            "table": {
                "columns": ["Band", "Shade"],
                "rows": [["Dawn", "blue ice"], ["Dusk", "green rock"]],
                "alt": "A cascading prism. The band shows faint copper streaks along ridge edges.",
            },
        },
        stem=[
            paragraph("Check the graph."),
            {"type": "math-display", "tex": "x=5", "alt": "A translucent coil."},
        ],
        figure={
            "spec": "figures/test.fig.yaml",
            "svg": "figures/test.svg",
            "alt": "A woven trellis.",
            "long_description": "Honeycomb pattern.",
        },
        rationale=[paragraph("Fine sediment settles beneath dense river currents.")],
    )
    b = item(
        B,
        "Look away.",
        options=["cascading prism", "Barn", "Beam", "Braid"],
        rationale=[
            paragraph(
                "Faint copper streaks along ridge edges. "
                "Fine sediment settles beneath dense river currents. "
                "A translucent coil. Blue ice. Sharp lilac petals. "
                "A woven trellis. Honeycomb pattern."
            )
        ],
    )
    figures = tmp_path / "items" / "sat-1" / "figures"
    figures.mkdir(parents=True)
    (figures / "test.fig.yaml").write_text("kind: dummy\n", encoding="utf-8")
    (figures / "test.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg"><text>Sharp lilac petals</text></svg>',
        encoding="utf-8",
    )
    report = audit(tmp_path, b, a)
    short = rows(report, "answer-phrase")
    assert set(short) == {(B, A)}
    matches = short[B, A]["evidence"]["matches"]
    assert {
        "kind": "short-phrase",
        "source": "key",
        "target": "stimulus alt",
        "text": "cascading prism",
    } in matches
    assert {match["target"] for match in matches} >= {
        "stimulus",
        "stimulus alt",
        "stem alt",
        "figure alt",
        "figure description",
        "figure label",
    }
    long = rows(report, "key-leak")
    assert set(long) == {(A, B), (B, A)}
    assert long[A, B]["evidence"]["matches"][0]["target"] == "rationale"
    assert {match["target"] for match in long[B, A]["evidence"]["matches"]} >= {
        "rationale",
        "stimulus alt",
    }
    assert short[B, A]["hashes"] == [
        item_hash(b, figures.parent),
        item_hash(a, figures.parent),
    ]
    assert report["inventory_hash"] == inventory_hash(report["inventory"])
    assert [entry["id"] for entry in report["inventory"]] == [A, B]
    assert list(report["rows"]) == sorted(report["rows"], key=lambda r: (r["rule"], r["items"]))
    assert all("adjudications" not in row and "status" not in row for row in report["rows"])
    assert report == audit(tmp_path, a, b)


def test_equation_chain_units_and_bare_number_negative(tmp_path: Path) -> None:
    a = item(
        A,
        "Ask what remains.",
        options=[r"\(\frac{3}{4}\) cm", "7", "8", "9"],
        rationale=[paragraph(r"The calculation gives \(x = 5 - 3 = 2\), then −7.5 kilograms.")],
    )
    b = item(B, "Labels: 5-3=2 and 0.75 cm.")
    c = item(C, "Labels: 4 cm, 7, 7.5 kilograms, 0.75 kilograms and 5+3=2.")
    found = rows(audit(tmp_path, c, b, a), "key-leak")
    assert set(found) == {(A, B)}
    assert found[A, B]["evidence"]["matches"] == [
        {"kind": "value-with-unit", "source": "key", "target": "stem", "text": "3/4 cm"},
        {"kind": "worked-equation", "source": "rationale", "target": "stem", "text": "5 - 3 = 2"},
    ]


def test_leaks_do_not_cross_options_or_mask_names_or_numbers(tmp_path: Path) -> None:
    a = item(A, "Look up.", options=["emerald otter", "Bark", "Berry", "Rope"])
    b = item(B, "Look down.", options=["Walrus", "Emerald", "Otter", "Braid"])
    c = item(
        C,
        "Indigo otter appears at 7.",
        rationale=[paragraph("A choice is a choice when it is a choice.")],
    )
    report = audit(
        tmp_path,
        a,
        b,
        c,
        registry={"namespaces": {"sat-1": {"objects": ["emerald otter", "indigo otter"]}}},
    )
    assert not rows(report, "key-leak")
    assert not rows(report, "answer-phrase")


def test_six_token_key_leak_checks_content_words_and_distractors(tmp_path: Path) -> None:
    phrase = "copper crystals form on cracked basalt"
    filler = "the answer is in the booklet"
    a = item(A, "Find the result.", options=[filler, "North", "South", "West"])
    b = item(B, "Read the list.", options=[phrase, filler, "Red", "Blue"])
    c = item(C, "Use the sketch.", options=["Birch", f"Because {phrase}", "Maple", "Pine"])
    found = rows(audit(tmp_path, b, c, a), "key-leak")
    assert set(found) == {(B, C)}
    assert found[B, C]["evidence"]["matches"] == [
        {"kind": "sequence", "source": "key", "target": "option B", "text": phrase}
    ]


def test_unreadable_inventory_and_repeated_ids_fail(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="expected an SAT items directory"):
        screen(tmp_path / "missing", tmp_path / "registry.yaml")
    record = item(A, "Count plots.")
    audit(tmp_path, record)
    root = tmp_path / "items"
    duplicate = root / "duplicate.yaml"
    duplicate.write_text(yaml.safe_dump(record), encoding="utf-8")
    with pytest.raises(ValueError, match=f"duplicate SAT item id {A}"):
        screen(root, tmp_path / "registry.yaml")
    duplicate.write_text("schema_version: 1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="item schema"):
        screen(root, tmp_path / "registry.yaml")


@pytest.mark.parametrize("command", ["text", "mathrm", "text ", "mathrm  "])
def test_registered_names_in_tex_text(tmp_path: Path, command: str) -> None:
    report = audit(
        tmp_path,
        item(A, rf"Find \(P(\{command}{{Alder Pond}})\)."),
        item(B, rf"Find \(P(\{command}{{Birch Pond}})\)."),
        registry={"namespaces": {"sat-1": {"settings": ["Alder Pond", "Birch Pond"]}}},
    )
    hit = rows(report, "prompt-similarity")[A, B]
    assert hit["score_ppm"] == 1_000_000
    assert hit["evidence"]["stream"] == "masked"
    assert set(rows(report, "math-template")) == {(A, B)}
    assert not rows(report, "stem-identical")


@pytest.mark.parametrize(
    ("key", "equivalent", "different", "expected"),
    [
        (r"\(12{,}000\ \mathrm {feet}\)", "12000 feet", "0 feet", "12000 feet"),
        ("12,000 feet", "12000 feet", "17,000 feet", "12000 feet"),
        (r"\(12{,}000\) feet", "12000 feet", "0 feet", "12000 feet"),
        ("$1,234,567.50", "1234567.5 dollars", "$1,234", "2469135/2 dollars"),
        ("10, 500 feet", "500 feet", "10500 feet", "500 feet"),
    ],
)
def test_grouped_quantity_clues(
    tmp_path: Path, key: str, equivalent: str, different: str, expected: str
) -> None:
    a = item(A, "Pick the distance.", options=[key, "7", "8", "9"])
    found = rows(audit(tmp_path, a, item(B, equivalent), item(C, different)), "key-leak")
    assert set(found) == {(A, B)}
    assert found[A, B]["evidence"]["matches"] == [
        {"kind": "value-with-unit", "source": "key", "target": "stem", "text": expected}
    ]


def test_equivalence_stem_without_tex_delimiters_still_matches_template(tmp_path: Path) -> None:
    report = audit(
        tmp_path,
        item(A, "Which expression is equivalent to 4(2x+3)−2x?"),
        item(B, r"Which expression is equivalent to \(3(4x+5)-7x\)?"),
        item(C, "Which expression is equivalent to 4(2x+3)+2x?"),
    )
    assert rows(report, "prompt-similarity")[A, B]["score_ppm"] == 1_000_000
    assert set(rows(report, "math-template")) == {(A, B)}
    assert not tokenize("Which word is equivalent to well-read?", None).templates
