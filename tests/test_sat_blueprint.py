"""SAT blueprints (#367): the generator, the constants and the validator on the positive path."""

from __future__ import annotations

import ast
import json
import re
from collections import Counter
from pathlib import Path

import pytest
from apcy import sat_blueprint as B
from apcy import sat_blueprint_constants as K
from apcy.schemas import SCHEMA_NAMES, schema_dir
from apcy.yamlio import load_yaml_text

ROOT = Path(__file__).resolve().parents[1]

# The canonical slot digests of the reference generator, one per form.
APPENDIX_B = {
    "sat-1": "a7bee92e62ef4440debf13dcaa5dc01699089274fba797e7bda3669557a0bd67",
    "sat-2": "071e3238501af8c974b368a81930d783dbcdd439a6b96a5af9f82333e9a61291",
    "sat-3": "7f70370463c62143ec9d70a768868f54593df8676e0d40cfdb1b64c93185ce9e",
    "sat-4": "0a57ab9418f1d6065cc3bbd38b594a707a466a35fc4c4f0d3be47cc2fa8065fe",
    "sat-5": "f6670c02093381fca89756121b80940efec579eed7118f51d92ec2352a7991fd",
}


@pytest.fixture(scope="module")
def forms() -> dict[str, dict]:
    return B.generate_all()


def test_each_form_matches_its_reference_digest(forms: dict[str, dict]) -> None:
    for name, digest in APPENDIX_B.items():
        assert B.slot_digest(forms[name]) == digest, name


def test_generated_forms_pass_the_validator(forms: dict[str, dict]) -> None:
    for name, record in forms.items():
        assert B.check_form(record, stem=name) == [], name
    assert B.check_batch(forms) == []


def test_735_unique_ids_and_the_batch_counts(forms: dict[str, dict]) -> None:
    slots = [s for f in forms.values() for m in f["modules"] for s in m["slots"]]
    assert len(slots) == 735 == K.BATCH_ITEMS
    assert len({s["id"] for s in slots}) == 735
    assert sum(1 for s in slots if s["pretest"]) == 60
    assert sum(1 for s in slots if not s["pretest"]) == 675
    assert sum(1 for s in slots if s["domain"].startswith("RW-")) == 405
    assert sum(1 for s in slots if s["domain"].startswith("M-")) == 330
    for name, record in forms.items():
        ids = [s["id"] for m in record["modules"] for s in m["slots"]]
        assert len(ids) == 147
        assert all(
            re.fullmatch(rf"{name}-(r1|r2-lower|r2-upper|m1|m2-lower|m2-upper)-q\d\d", i)
            for i in ids
        )


def test_all_twenty_paths_present_98_score_90_and_pretest_8(forms: dict[str, dict]) -> None:
    """Recounted here, not through the validator, so the two cannot share a mistake."""
    paths = 0
    for record in forms.values():
        by_id = {m["id"]: m for m in record["modules"]}
        assert [p["id"] for p in record["paths"]] == ["ll", "lu", "ul", "uu"]
        for path in record["paths"]:
            paths += 1
            slots = [s for name in path["modules"] for s in by_id[name]["slots"]]
            assert len(slots) == 98
            assert sum(1 for s in slots if not s["pretest"]) == 90
            assert sum(1 for s in slots if s["pretest"]) == 8
            assert sum(by_id[name]["minutes"] for name in path["modules"]) == 134
            rw = [s for s in slots if s["domain"].startswith("RW-")]
            assert (len(rw), len(slots) - len(rw)) == (54, 44)
            presented = Counter(s["domain"] for s in slots)
            scored = Counter(s["domain"] for s in slots if not s["pretest"])
            assert [presented[d] for d in K.RW_DOMAINS] == [14, 15, 11, 14]
            assert [presented[d] for d in K.MATH_DOMAINS] == [15, 15, 7, 7]
            assert [scored[d] for d in K.RW_DOMAINS] == [13, 14, 10, 13]
            assert [scored[d] for d in K.MATH_DOMAINS] == [14, 14, 6, 6]
            assert {s["skill"] for s in slots} == set(K.SKILL_IDS)
            math = [s for s in slots if s["domain"].startswith("M-")]
            assert sum(1 for s in math if s["format"] == "spr") == 11
            assert sum(1 for s in math if s["format"] == "spr" and not s["pretest"]) == 10
            assert all(s["format"] == "choice-4" for s in rw)
            # One pretest slot in each domain of each section on every path.
            pretest = Counter(s["domain"] for s in slots if s["pretest"])
            assert all(pretest[d] == 1 for d in (*K.RW_DOMAINS, *K.MATH_DOMAINS))
    assert paths == 20


def test_scored_counts_equal_the_published_shares(forms: dict[str, dict]) -> None:
    record = forms["sat-1"]
    by_id = {m["id"]: m for m in record["modules"]}
    slots = [
        s
        for name in record["paths"][0]["modules"]
        for s in by_id[name]["slots"]
        if not s["pretest"]
    ]
    counts = Counter(s["domain"] for s in slots)
    for domain, share in K.DOMAIN_SHARES.items():
        total = 50 if domain.startswith("RW-") else 40
        assert counts[domain] * 100 == share * total, domain


def test_alternatives_are_twins_and_the_upper_band_is_never_lower(forms: dict[str, dict]) -> None:
    index = K.BAND_INDEX
    for record in forms.values():
        by_id = {m["id"]: m for m in record["modules"]}
        for lower, upper in (("r2-lower", "r2-upper"), ("m2-lower", "m2-upper")):
            for low, high in zip(by_id[lower]["slots"], by_id[upper]["slots"], strict=True):
                for field in ("domain", "skill", "format", "pretest", "stimulus"):
                    assert low[field] == high[field]
                assert index[high["difficulty"]] >= index[low["difficulty"]]
            assert by_id[lower]["tools"] == by_id[upper]["tools"]


def test_the_gap_between_alternatives_is_at_least_a_half(forms: dict[str, dict]) -> None:
    for record in forms.values():
        by_id = {m["id"]: m for m in record["modules"]}

        def mean(name: str, scored_only: bool) -> float:
            slots = [s for s in by_id[name]["slots"] if not (scored_only and s["pretest"])]
            return sum(K.BAND_INDEX[s["difficulty"]] for s in slots) / len(slots)

        for source, lower, upper in K.ROUTES:
            for scored_only in (False, True):
                low, first, high = (mean(n, scored_only) for n in (lower, source, upper))
                assert low < first < high
                assert high - low >= 0.5


def test_no_routing_threshold_and_no_key_in_a_blueprint(forms: dict[str, dict]) -> None:
    for name, record in forms.items():
        text = B.dump_yaml(record)
        assert "threshold" not in text and "key" not in text.lower().replace("keep", ""), name
        for entry in record["plan"]:
            if entry["type"] == "route":
                assert entry["rule"] == {"kind": "min-correct", "v": 1}
        assert [e["scorable"] for e in record["plan"] if e["type"] == "route"] == [25, 20]


def test_yaml_output_round_trips_through_the_strict_loader(forms: dict[str, dict]) -> None:
    for name, record in forms.items():
        text = B.dump_yaml(record)
        assert load_yaml_text(text) == record, name
        assert text.endswith("\n") and "\t" not in text
        assert B.dump_yaml(B.build_form(int(name[-1]))) == text, "generation is deterministic"


def test_write_forms_writes_the_five_manifests(tmp_path: Path, forms: dict[str, dict]) -> None:
    written = B.write_forms(tmp_path / "out")
    assert [p.name for p in written] == [f"sat-{n}.yaml" for n in range(1, 6)]
    for path in written:
        assert path.read_text(encoding="utf-8") == B.dump_yaml(forms[path.stem])
    violations, read = B.check_root(tmp_path / "out")
    assert violations == [] and read == 5


def test_form_out_of_range_is_refused() -> None:
    with pytest.raises(ValueError):
        B.build_form(6)


def test_schema_is_registered_closed_and_draft_2020_12() -> None:
    for name in (
        "sat-blueprint",
        "sat-review-blueprint",
        "sat-review-checks",
        "sat-review-screen",
        "sat-authored",
    ):
        assert name in SCHEMA_NAMES
    document = json.loads((schema_dir() / "sat-blueprint.schema.json").read_text(encoding="utf-8"))
    assert document["$schema"] == "https://json-schema.org/draft/2020-12/schema"

    def walk(node, path="#"):
        if isinstance(node, dict):
            if node.get("type") == "object" and "properties" in node:
                assert node.get("additionalProperties") is False, f"open object at {path}"
            for key, value in node.items():
                walk(value, f"{path}/{key}")
        elif isinstance(node, list):
            for index, value in enumerate(node):
                walk(value, f"{path}/{index}")

    walk(document)
    for name in ("sat-review-blueprint", "sat-review-checks", "sat-review-screen", "sat-authored"):
        walk(json.loads((schema_dir() / f"{name}.schema.json").read_text(encoding="utf-8")))


# -- constants ---------------------------------------------------------------------------------

MARKER = re.compile(r"^# (FACT (?P<file>\S+?):(?P<first>\d+)(?:-(?P<last>\d+))?:|PRACTICE|DERIVED)")


def _constants() -> list[tuple[str, str]]:
    """Every top-level constant with the first line of the comment block above it."""
    source = (ROOT / "tools/apcy/sat_blueprint_constants.py").read_text(encoding="utf-8")
    lines = source.splitlines()
    found = []
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if not name.isupper():
                continue
            top = node.lineno - 2
            first = None
            while top >= 0 and lines[top].startswith("#"):
                first = lines[top]
                top -= 1
            found.append((name, first or ""))
    return found


def test_every_constant_is_tagged_fact_practice_or_derived() -> None:
    constants = _constants()
    assert len(constants) > 100
    for name, marker in constants:
        match = MARKER.match(marker)
        assert match, f"{name} has no FACT / PRACTICE / DERIVED marker"
        if match["file"]:
            path = ROOT / match["file"]
            assert path.is_file(), f"{name}: {match['file']} does not exist"
            length = len(path.read_text(encoding="utf-8").splitlines())
            assert int(match["last"] or match["first"]) <= length, f"{name}: locator past the end"


def test_fact_constants_agree_with_the_certified_spec() -> None:
    text = (ROOT / "specs/sat/blueprint.md").read_text(encoding="utf-8")
    rows = {
        m[0]: m
        for m in re.findall(
            r"^\| (Reading and Writing|Math|Total) \| ([^|]*)\| (\d+) \| (\d+) \| ([^|]*)\|",
            text,
            re.M,
        )
    }
    assert rows["Reading and Writing"][2:4] == (str(K.PATH_RW_PRESENTED), str(K.PATH_RW_SCORED))
    assert f"2 × {K.RW_MODULE_SLOTS}" in rows["Reading and Writing"][1]
    assert f"2 × {K.RW_MODULE_MINUTES} min" in rows["Reading and Writing"][4]
    assert rows["Math"][2:4] == (str(K.PATH_MATH_PRESENTED), str(K.PATH_MATH_SCORED))
    assert f"2 × {K.MATH_MODULE_SLOTS}" in rows["Math"][1]
    assert f"2 × {K.MATH_MODULE_MINUTES} min" in rows["Math"][4]
    assert (rows["Total"][2], rows["Total"][3]) == (str(K.PATH_PRESENTED), str(K.PATH_SCORED))
    assert f"{K.PATH_MINUTES} min" in rows["Total"][4]
    assert f"{K.BREAK_MINUTES}-minute pause" in text
    assert "two unscored pretest items" in text.replace("\n", " ")


def test_taxonomy_constants_equal_the_spec_table() -> None:
    text = (ROOT / "specs/sat/blueprint.md").read_text(encoding="utf-8")
    table = re.findall(r"^\| ((?:RW|M)-[A-Z]+) \| [^|]+ \| (\d+)% \| ([^|]+) \|$", text, re.M)
    assert [row[0] for row in table] == [*K.RW_DOMAINS, *K.MATH_DOMAINS]
    assert {row[0]: int(row[1]) for row in table} == K.DOMAIN_SHARES
    for domain, _share, skills in table:
        assert tuple(re.findall(r"\b((?:RW|M)-[A-Z]+-\d\d)\b", skills)) == K.DOMAIN_SKILLS[domain]
    assert len(K.SKILL_IDS) == 30


def test_spec_pins_match_the_working_tree() -> None:
    for file, blob in K.SPEC_PINS:
        assert B.git_blob_id((ROOT / file).read_bytes()) == blob, file


def test_the_derived_counts_follow_from_the_facts() -> None:
    assert (K.FORM_ITEMS, K.RW_ITEMS, K.MATH_ITEMS, K.FORM_PRETEST) == (147, 81, 66, 12)
    assert (K.PATH_PRESENTED, K.PATH_SCORED, K.PATH_PRETEST, K.PATH_MINUTES) == (98, 90, 8, 134)
    assert (K.BATCH_ITEMS, K.BATCH_RW, K.BATCH_MATH, K.BATCH_PRETEST, K.BATCH_PATHS) == (
        735,
        405,
        330,
        60,
        20,
    )
    for module, counts in K.MODULE_DOMAINS.items():
        assert sum(counts) == K.SECTION_SLOTS[K.MODULE_SECTION[module]]
        assert sum(K.MODULE_MIX[module]) == K.SECTION_SLOTS[K.MODULE_SECTION[module]]
    assert sum(K.PATH_DOMAINS_PRESENTED.values()) == K.PATH_PRESENTED


# -- the legacy blueprint tooling is untouched -------------------------------------------------


def test_legacy_blueprint_check_still_passes_and_ignores_the_sat_directory(capsys) -> None:
    from apcy.blueprint import blueprint_files
    from apcy.blueprint_cli import blueprint_main

    status = blueprint_main(
        [
            "check",
            "blueprints/fixtures",
            "--index",
            "blueprints/fixtures/index.yaml",
            "--exams",
            "2",
        ]
    )
    assert status == 0, capsys.readouterr().err
    found = blueprint_files([ROOT / "blueprints"])
    assert [p.name for p in found] == [f"exam-{n}.yaml" for n in range(1, 6)]
    assert blueprint_main([]) == 2
    assert blueprint_main(["bogus"]) == 2


def test_readme_tables_equal_the_generator_output() -> None:
    import sat_blueprint_tables

    assert sat_blueprint_tables.main([]) == 0
