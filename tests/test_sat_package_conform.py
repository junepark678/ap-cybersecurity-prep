"""Complete-package conformance uses synthetic item records and the committed SAT freeze."""

from __future__ import annotations

import copy
import shutil
from pathlib import Path

import pytest
import yaml
from apcy import sat_items
from apcy.blueprint_cli import blueprint_main
from apcy.package import sha256_hex
from apcy.versioned import _script, compile_plan, load_compiled_package
from apcy.yamlio import load_yaml

FORM = "sat-1"
ROOT = Path("blueprints/sat")
REVIEWS = Path("reviews/sat")


@pytest.fixture(scope="module")
def complete_fixture(tmp_path_factory):
    root = tmp_path_factory.mktemp("sat-package")
    base = root / "items" / FORM
    (base / "figures").mkdir(parents=True)
    record = load_yaml(ROOT / f"{FORM}.yaml")
    items = {}
    for index, (name, (module, slot)) in enumerate(sat_items.reservations(record).items()):
        value = 101 + index
        exact = str(value)
        item = {
            "schema_version": 1,
            "revision": record["blueprint_version"],
            "form": FORM,
            "id": name,
            "slot": {k: v for k, v in slot.items() if k != "id"} | {"module": module["id"]},
            "provenance": {
                "author": {"model": "synthetic-fixture", "family": "fixture"},
                "original": True,
                "statement": "Generated arithmetic for the complete package conformance fixture.",
            },
            "fingerprint": {
                "task_shape": "add",
                "concept": "sum",
                "evidence_kind": "arithmetic",
                "direction": "compute",
            },
            "stem": [{"type": "paragraph", "text": f"What is {value - 3} plus 3?"}],
            "rationale": [{"type": "paragraph", "text": f"Adding 3 gives {exact}."}],
        }
        if slot["format"] == "choice-4":
            key_index = index % 4
            item["key"] = sat_items.LETTERS[key_index]
            item["options"] = {
                letter: str(value - key_index + offset)
                for offset, letter in enumerate(sat_items.LETTERS)
            }
            item["distractors"] = [
                {"option": letter, "error": "wrong-sum", "note": "This is a different sum."}
                for letter in sat_items.LETTERS
                if letter != item["key"]
            ]
        else:
            item["key"] = [exact]
            item["distractors"] = [
                {
                    "value": str(value + offset),
                    "error": "wrong-sum",
                    "note": "This is a different sum.",
                }
                for offset in (-1, 1)
            ]
        if name == "sat-1-m1-q02":
            figure = f"figures/{name}.svg"
            shutil.copyfile("exams/fixtures/fx-figure/figures/graph-single.svg", base / figure)
            item["stem"].append({"type": "figure"})
            item["figure"] = {
                "svg": figure,
                "spec": f"figures/{name}.fig.yaml",
                "alt": "A rising line.",
                "long_description": "The line rises as it moves from left to right.",
            }
        items[name] = item
        (base / f"{name}.yaml").write_text(yaml.safe_dump(item), encoding="utf-8")

    compiled = root / "compiled"
    source = sat_items.plan_source(record, items, base, root / "source", complete=True)
    compile_plan(source, compiled)
    return root, record, items


def run(capsys, compiled, items, *options) -> tuple[int, str, str]:
    status = blueprint_main(
        [
            "sat",
            "conform",
            "--package",
            str(compiled),
            "--items-root",
            str(items),
            *options,
        ]
    )
    captured = capsys.readouterr()
    return status, captured.out, captured.err


def test_compiled_synthetic_form_conforms_on_all_four_paths(complete_fixture, capsys):
    root, _, _ = complete_fixture
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    status, out, err = run(capsys, root / "compiled", root / "items")
    assert status == 0, err
    counts = "98 questions, 90 scored, 8 pretest, 134 timed minutes"
    assert out.splitlines() == [
        f"path ll: r1 → r2-lower → m1 → m2-lower ({counts})",
        "unused on ll: r2-upper, m2-upper",
        f"path lu: r1 → r2-lower → m1 → m2-upper ({counts})",
        "unused on lu: r2-upper, m2-lower",
        f"path ul: r1 → r2-upper → m1 → m2-lower ({counts})",
        "unused on ul: r2-lower, m2-upper",
        f"path uu: r1 → r2-upper → m1 → m2-upper ({counts})",
        "unused on uu: r2-lower, m2-lower",
        "apcy blueprint sat conform: ok (complete package)",
    ]
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == before


def repackage(directory, manifest, assets):
    """Restamp a changed delivery package so semantic failures cannot hide behind stale hashes."""
    manifest = copy.deepcopy(manifest)
    manifest.pop("manifest_hash")
    manifest["asset_hashes"] = {
        kind: {module: sha256_hex(payload) for module, payload in rows.items()}
        for kind, rows in assets.items()
    }
    manifest["plan_hash"] = sha256_hex(
        {"plan": manifest["plan"], "profile": manifest["profile"], "assets": assets}
    )
    manifest["manifest_hash"] = sha256_hex(manifest)
    directory.mkdir()
    _script(directory / "plan.js", "plan", "plan", manifest, manifest)
    for kind, rows in assets.items():
        (directory / kind).mkdir()
        for mid, payload in rows.items():
            _script(directory / kind / f"{mid}.js", f"{kind}/{mid}", kind, manifest, payload)


def swapped_options(item):
    item["options"][0], item["options"][1] = item["options"][1], item["options"][0]


def different_branch_keys(assets):
    lower = assets["answers"]["m2-lower"]["items"]
    upper = assets["answers"]["m2-upper"]["items"]
    # Twin slots have the same format and pretest flag. Transposing both modules' contents
    # preserves counts, kinds and item IDs while grading against the wrong branch's answers.
    for name in tuple(lower):
        twin = name.replace("m2-lower", "m2-upper")
        lower[name], upper[twin] = upper[twin], lower[name]


def repin_thresholds(manifest, assets):
    for index, mid, threshold in ((1, "r1", 14), (4, "m1", 13)):
        manifest["profile"]["route_rules"][mid]["threshold"] = threshold
        manifest["plan"]["slots"][index]["rule"]["threshold"] = threshold
        assets["route-keys"][mid]["rule"]["threshold"] = threshold


@pytest.mark.parametrize(
    ("edit", "diagnostic"),
    [
        (lambda m, a: m["plan"]["modules"].reverse(), "package order"),
        (lambda m, a: m["plan"]["modules"][0]["items"].reverse(), "summary ids and order"),
        (lambda m, a: a["questions"]["m2-upper"]["items"].reverse(), "question ids and order"),
        (lambda m, a: a["questions"]["r1"]["items"][0].update(number=2), "different number"),
        (
            lambda m, a: a["questions"]["r1"]["items"][0].update(domain="RW-S", skill="RW-S-01"),
            "different skill",
        ),
        (lambda m, a: a["questions"]["r1"]["items"][0].update(kind="numeric"), "different kind"),
        (lambda m, a: swapped_options(a["questions"]["r1"]["items"][0]), "different options"),
        (lambda m, a: m["plan"]["modules"][1].update(minutes=31), "different minutes"),
        (lambda m, a: m["plan"]["modules"][3]["tools"].update(reference=False), "different tools"),
        (lambda m, a: m["plan"]["slots"][2].update(minutes=9), "frozen plan entry"),
        (
            lambda m, a: m["plan"]["slots"][1].update(lower="r2-upper", upper="r2-lower"),
            "frozen plan entry",
        ),
        (lambda m, a: m["profile"]["route_rules"]["r1"].update(threshold=14), "package profile"),
        (repin_thresholds, "package profile"),
        (lambda m, a: m["plan"]["slots"][1]["rule"].update(threshold=14), "package route"),
        (lambda m, a: m["plan"]["slots"][4]["rule"].update(threshold=13), "package route"),
        (lambda m, a: a["route-keys"]["m1"]["rule"].update(threshold=13), "package route keys"),
        (
            lambda m, a: a["route-keys"]["r1"]["keys"].update({"sat-1-r1-q04": "A"}),
            "scored key ids",
        ),
        (
            lambda m, a: a["route-keys"]["m1"]["keys"].update({"sat-1-m1-q05": "150"}),
            "sat-1-m1-q05: package route keys",
        ),
        (
            lambda m, a: a["answers"]["r1"]["items"].update({"sat-1-r1-q04": {"key": "A"}}),
            "scored answer ids",
        ),
        (
            lambda m, a: a["answers"]["r1"]["items"]["sat-1-r1-q01"].pop("rationale"),
            "different rationale",
        ),
        (lambda m, a: different_branch_keys(a), "sat-1-m2-upper-q01: package answer"),
    ],
)
def test_self_consistent_package_drift_fails(complete_fixture, tmp_path, capsys, edit, diagnostic):
    root, _, _ = complete_fixture
    manifest, assets = load_compiled_package(root / "compiled")
    edit(manifest, assets)
    compiled = tmp_path / "changed"
    repackage(compiled, manifest, assets)
    shutil.copytree(root / "compiled" / "figures", compiled / "figures")
    status, out, err = run(capsys, compiled, root / "items")
    assert status == 1 and diagnostic in err
    assert "path " not in out and "package load" not in err


@pytest.mark.parametrize(
    "asset", ["questions/m2-upper.js", "route-keys/r1.js", "answers/r2-lower.js"]
)
def test_missing_separate_asset_fails(complete_fixture, tmp_path, capsys, asset):
    root, _, _ = complete_fixture
    compiled = shutil.copytree(root / "compiled", tmp_path / "missing")
    (compiled / asset).unlink()
    status, out, err = run(capsys, compiled, root / "items")
    assert status == 1 and asset in err and "package load" in err
    assert not out


def test_changed_figure_bytes_fail(complete_fixture, tmp_path, capsys):
    root, _, _ = complete_fixture
    compiled = shutil.copytree(root / "compiled", tmp_path / "changed")
    figure = compiled / "figures" / "sat-1-m1-q02.svg"
    figure.write_bytes(figure.read_bytes() + b"\n")
    status, out, err = run(capsys, compiled, root / "items")
    assert status == 1 and "figure hash disagrees" in err and not out


def test_changed_answer_asset_fails_its_manifest_hash(complete_fixture, tmp_path, capsys):
    root, _, _ = complete_fixture
    compiled = shutil.copytree(root / "compiled", tmp_path / "changed")
    manifest, assets = load_compiled_package(compiled)
    payload = assets["answers"]["r1"]
    payload["items"]["sat-1-r1-q01"]["key"] = "D"
    _script(compiled / "answers/r1.js", "answers/r1", "answers", manifest, payload)
    status, out, err = run(capsys, compiled, root / "items")
    assert status == 1 and "answers/r1.js: asset hash disagrees" in err and not out


def test_package_options_are_distinct_from_authored_projection_options(capsys):
    for options in (["--package", "compiled", "authored.yaml"], ["--reviews", "reviews"]):
        assert blueprint_main(["sat", "conform", *options]) == 2
        assert "apcy blueprint sat conform" in capsys.readouterr().err


def test_a_stale_or_missing_freeze_fails(complete_fixture, tmp_path, capsys):
    root, _, _ = complete_fixture
    reviews = tmp_path / "reviews"
    options = ("--reviews", str(reviews))
    status, _, err = run(capsys, root / "compiled", root / "items", *options)
    assert status == 1 and "package freeze" in err

    (reviews / FORM).mkdir(parents=True)
    evidence = load_yaml(REVIEWS / FORM / "blueprint.yaml")
    evidence["rounds"][-1]["blueprint_hash"] = "0" * 64
    (reviews / FORM / "blueprint.yaml").write_text(yaml.safe_dump(evidence), encoding="utf-8")
    status, _, err = run(capsys, root / "compiled", root / "items", *options)
    assert status == 1 and "evidence hash" in err


def test_an_incomplete_authored_form_and_a_compiled_scaffold_fail(
    complete_fixture, tmp_path, capsys
):
    root, record, items = complete_fixture
    items = dict(items)
    missing = "sat-1-m2-upper-q22"
    del items[missing]
    partial = shutil.copytree(root / "items", tmp_path / "partial")
    (partial / FORM / f"{missing}.yaml").unlink()
    status, _, err = run(capsys, root / "compiled", partial)
    assert status == 1 and "conform count" in err and missing in err

    source = sat_items.plan_source(
        record,
        items,
        root / "items" / FORM,
        tmp_path / "source",
        complete=True,
        scaffold=True,
    )
    compiled = tmp_path / "scaffold"
    compile_plan(source, compiled)
    status, out, err = run(capsys, compiled, root / "items")
    assert status == 1 and f"{missing}: package placeholder" in err
    assert not out
