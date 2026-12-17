"""Temporary topic banks exercise the production CLI and gates without shipping drills."""

import shutil
import sys
from pathlib import Path

import pytest
import yaml
from apcy import cli, drill_bank
from apcy.content_lint import check_registry, safety, style
from apcy.drill_checks import check_isolation, check_plans
from apcy.framework_constants import TOPICS_PER_UNIT
from apcy.validate import Report, validate_drills
from apcy.yamlio import load_yaml
from helpers import edit_yaml
from markdown_it import MarkdownIt

REPO = Path(__file__).resolve().parents[1]
ROOT = drill_bank.ROOT
TOPIC = ROOT / "unit-1/topic-1.1"
FIRST = TOPIC / "items/q01.yaml"
WORKSHEET, ANSWERS = (TOPIC / name for name in drill_bank.SHEETS)


def run(*args):
    with pytest.MonkeyPatch.context() as patch, pytest.raises(SystemExit) as result:
        patch.setattr(sys, "argv", ["apcy", *map(str, args)])
        cli.main()
    return result.value.code


def paragraph(text):
    return [{"type": "paragraph", "text": text}]


def write_topic(code="1.1", keys="ABC"):
    unit = code[0]
    exam = "drill-" + code.replace(".", "-")
    folder = ROOT / f"unit-{unit}/topic-{code}/items"
    folder.mkdir(parents=True)
    for n, key in enumerate(keys, 1):
        item = load_yaml(REPO / "exams/fixtures/fx-verify/items/q17.yaml")
        item.update(
            bank="drill",
            exam=exam,
            number=n,
            id=f"{exam}-q{n:02d}",
            scenario="study-test-catalog",
            unit=unit,
            topic=code,
            lo=f"{code}.A",
            ek=[f"{code}.A.1"],
            key=key,
            stimulus=None,
            artifacts=[],
            stem=paragraph(f"Prompt {n} from Pinecross Library"),
            options={k: paragraph(f"Choice {k}") for k in "DCBA"},
            explanation=paragraph(f"Feedback {n}"),
            option_evidence={k: f"Evidence {k}" for k in "ABCD"},
            review_note=drill_bank.DEMANDS[(n - 1) % 3] + ": hidden editorial note",
            fingerprint=dict(
                task_shape="construct",
                concept=f"sample-{n}",
                evidence_kind=f"evidence-{n}",
                direction=f"direction-{n}",
            ),
        )
        (folder / f"q{n:02d}.yaml").write_text(yaml.safe_dump(item, sort_keys=False))


@pytest.fixture
def bank(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    for folder in ("registry", "blueprints", "specs/framework"):
        shutil.copytree(REPO / folder, tmp_path / folder)
    shutil.copy(REPO / "specs/calibration.yaml", "specs")
    write_topic()
    return tmp_path


def validated():
    report = Report()
    topics = validate_drills(ROOT, report)
    assert not report.errors, report.errors
    return topics


def test_deposited_units_cover_all_their_topics():
    # Units can land independently. Once present each includes its full framework set.
    for n, count in enumerate(TOPICS_PER_UNIT, 1):
        unit = ROOT / f"unit-{n}"
        if unit.exists():
            assert set(unit.glob("topic-*")) == {unit / f"topic-{n}.{i + 1}" for i in range(count)}


def test_make_check_keeps_both_banks():
    gates = (REPO / "registry/gates.txt").read_text().splitlines()
    for cmd in (
        "validate study/drills",
        "verify study/drills",
        "study drills --check",
        "drills generate --check",
        "dupes",
        "validate exams/fixtures schemas/samples",
        "verify exams/fixtures",
    ):
        assert f"uv run apcy {cmd}" in gates


def test_independent_generator_and_empty_bank(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    other = ROOT / "generated/unit-1/answers.md"
    other.parent.mkdir(parents=True)
    other.write_bytes(b"from a separate command\r\n")
    (other.parent / "q01.yaml").write_text("not: [a topic record")
    assert run("study", "drills") == run("study", "drills", "--check") == 0
    assert run("validate", ROOT) == run("verify", ROOT) == 0
    assert run("dupes") == 0
    assert other.read_bytes() == b"from a separate command\r\n"
    assert run("verify", other.parent) == 1
    assert set(ROOT.iterdir()) == {ROOT / "generated"}


def test_sheets_are_deterministic_and_sealed(bank, capsys):
    write_topic("1.2", "DCBA")
    assert run("study", "drills", "--check") == 1
    assert not WORKSHEET.exists() and not ANSWERS.exists()
    assert run("study", "drills") == 0
    assert run("study", "drills", "--check") == 0
    worksheet = WORKSHEET.read_text()
    answers = ANSWERS.read_text()
    assert [worksheet.index(f"Choice {letter}") for letter in "ABCD"] == sorted(
        worksheet.index(f"Choice {letter}") for letter in "ABCD"
    )
    assert worksheet.index("Prompt 1") < worksheet.index("Prompt 2") < worksheet.index("Prompt 3")
    for private in ("Evidence", "Feedback", "hidden editorial note", "study-test-catalog", "1.1.A"):
        assert private not in worksheet
    assert all(f"Evidence {k}" in answers for k in "ABCD")
    assert "Feedback 1" in answers and "Question 1 • A" in answers
    assert "hidden editorial note" not in answers
    assert "Prompt 4" in (TOPIC.parent / "topic-1.2/worksheet.md").read_text()
    edit_yaml(FIRST, lambda d: d.update(key="D", explanation=paragraph("Updated answer")))
    assert run("study", "drills", "--check") == 1
    assert ANSWERS.read_text() == answers
    assert run("study", "drills") == 0
    assert WORKSHEET.read_text() == worksheet
    assert "Updated answer" in ANSWERS.read_text() and "Question 1 • D" in ANSWERS.read_text()
    WORKSHEET.write_bytes(WORKSHEET.read_bytes().replace(b"\n", b"\r\n"))
    capsys.readouterr()
    assert run("study", "drills", "--check") == 1
    assert "worksheet.md: missing or stale" in capsys.readouterr().err
    assert b"\r\n" in WORKSHEET.read_bytes()


def test_renders_complete_block_vocabulary(bank):
    (TOPIC / "figures").mkdir()
    (TOPIC / "figures/example.svg").write_text("<svg/>")
    blocks = [
        dict(type="paragraph", text=["Before ", {"em": "emphasis"}, {"code": "a<b"}, " after"]),
        dict(type="list", style="ordered", items=["Step one", "Step two"]),
        dict(
            type="table",
            caption="Matrix",
            columns=["Name", "Value"],
            rows=[["A | B", [{"code": "R&D"}]]],
            row_numbers=True,
            first_row=8,
        ),
        dict(type="log", caption="Entries", rows=[dict(n=13, text="  audit   line")]),
        dict(type="figure", src="figures/example.svg", alt='A "sketch"', caption=["Diagram"]),
        dict(
            type="message",
            headers=[dict(name="Subject", value="Header & details")],
            body=[
                dict(type="list", style="unordered", items=["Nested list"]),
                dict(type="code", variant="terminal", text="~~~/\n~~~~\n  <literal>\n"),
            ],
        ),
        dict(type="excerpt", title="Our policy", body=paragraph(["Do ", {"em": "this"}])),
    ]
    edit_yaml(
        FIRST,
        lambda d: d.update(
            stimulus={"blocks": blocks},
            artifacts=["table", "log", "figure", "message", "terminal", "excerpt", "code"],
            options={
                **d["options"],
                "B": [*paragraph("Choice B"), dict(type="code", text="B tail")],
            },
            explanation=[*paragraph("Visible answer"), *blocks],
        ),
    )
    assert run("study", "drills") == 0
    for file in (WORKSHEET, ANSWERS):
        html = MarkdownIt("commonmark").render(file.read_text())
        for fragment in (
            "Before <em>emphasis</em><code>a&lt;b</code> after",
            "Step one",
            "Step two",
            "<ol>",
            "Matrix",
            "<th>Value</th>",
            "<td>8</td>",
            "A | B",
            "R&amp;D",
            "Entries",
            "13    audit   line",
            'src="figures/example.svg"',
            "A &quot;sketch&quot;",
            "Diagram",
            "Subject: Header &amp; details",
            "<ul>",
            "Nested list",
            "~~~~\n  &lt;literal&gt;",
            "Our policy",
            "Do <em>this</em>",
        ):
            assert fragment in html
    assert "B tail" in WORKSHEET.read_text()
    assert WORKSHEET.read_text().index("Our policy") < WORKSHEET.read_text().index("Prompt 1")
    assert "Visible answer" not in WORKSHEET.read_text()


@pytest.mark.parametrize(
    ("change", "expected"),
    [
        ({"bank": "exam"}, "bank"),
        ({"exam": "drill-1-2"}, "exam"),
        ({"id": "drill-1-2-q01"}, "id"),
        ({"number": 2}, "number"),
        ({"topic": "1.2"}, "topic"),
        ({"unit": "2"}, "unit"),
        ({"lo": "1.2.A"}, "lo"),
        ({"ek": ["1.2.A.1"]}, "ek"),
        ({"skill_category": 2, "skill": "1.B"}, "skill"),
        ({"set_id": "drill-1-1-s01", "stimulus": {"ref": "drill-1-1-s01"}}, "inline"),
        ({"runner_up": {"option": "A", "why": "Almost"}}, "runner_up"),
        ({"option_evidence": {}}, "option_evidence"),
        ({"artifacts": ["code"]}, "artifacts"),
        ({"review_note": "application"}, "missing demand: recognition"),
        ({"review_note": "recognitions"}, "review_note"),
        ({"stem": [dict(type="figure", src="figures/missing.svg", alt="Missing")]}, "figure"),
        (
            {"stimulus": {"blocks": [dict(type="table", columns=["X"], rows=[["a", "b"]])]}},
            "header has 1",
        ),
    ],
)
def test_record_contract(bank, change, expected, capsys):
    edit_yaml(FIRST, lambda d: d.update(change))
    for cmd in ("validate", "verify"):
        assert run(cmd, FIRST) == 1
        assert expected in capsys.readouterr().err


def test_balance_is_per_unit_and_inclusive(bank, capsys):
    shutil.rmtree(TOPIC)
    write_topic(keys="AAAA")  # four minus a target of one is still allowed
    write_topic("2.1", "DDDD")
    assert run("validate", ROOT) == 0
    write_topic("1.2", "ABCA")
    assert run("validate", ROOT) == 1
    assert "unit-1: key A occurs 6" in capsys.readouterr().err


@pytest.mark.parametrize(
    "bad",
    [
        "unit-0/topic-0.1/items/q01.yaml",
        "unit-1/topic-2.1/items/q01.yaml",
        "unit-1/topic-1.6/items/q01.yaml",
        "unit-1/topic-1.1/items/q4.yaml",
        "unit-1/topic-1.1/items/q04.yml",
        "unit-1/topic-1.1/items/q05.yaml",
        "unit-1/topic-1.1/questions/q04.yaml",
        "unit-1/topic-1.1/manifest.yaml",
        "unit-2/topic-2.1/answers.md",
        "unit-1/worksheet.md",
        "orphan.yaml",
    ],
)
def test_bad_paths_are_not_skipped(bank, bad, capsys):
    path = ROOT / bad
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("unreadable: [")
    for args in (("validate", ROOT), ("verify", ROOT), ("study", "drills", "--check")):
        assert run(*args) == 1
        error_path = Path(capsys.readouterr().err.split(":", 1)[0])
        assert error_path != ROOT and path.is_relative_to(error_path)


def test_gap_duplicate_keys_and_symlink_fail_closed(bank, capsys):
    FIRST.rename(FIRST.with_name("q04.yaml"))
    assert run("verify", TOPIC) == 1
    assert "consecutive" in capsys.readouterr().err
    FIRST.with_name("q04.yaml").rename(FIRST)
    WORKSHEET.symlink_to(FIRST)
    original = FIRST.read_bytes()
    assert run("study", "drills") == 1
    assert FIRST.read_bytes() == original
    WORKSHEET.unlink()
    FIRST.write_bytes(original + b"\nnumber: 3\n")
    assert run("validate", ROOT) == 1
    assert "repeated key" in capsys.readouterr().err


def test_verify_real_hook_and_preserve_exam_requirements(bank, capsys):
    computed = load_yaml(REPO / "exams/fixtures/fx-verify/items/q01.yaml")
    fields = ("stimulus", "artifacts", "stem", "options", "verification", "key")
    edit_yaml(FIRST, lambda item: item.update({k: computed[k] for k in fields}))
    for target in (ROOT, TOPIC.parent, TOPIC, FIRST.parent, FIRST.resolve()):
        assert run("verify", target) == 0
        assert "1 script-verified, 2 conceptual" in capsys.readouterr().out
    edit_yaml(FIRST, lambda item: item.update(key="A"))
    assert run("verify", ROOT) == 1
    assert "selects B" in capsys.readouterr().err
    unrelated = Path("other/topic-1.1")
    shutil.copytree(TOPIC, unrelated)
    nested = Path("exams/exam-1/study/drills")
    nested.mkdir(parents=True)
    for target in (
        unrelated,
        nested,
        Path("missing"),
        ROOT / "unit-4",
        FIRST.with_name("q04.yaml"),
    ):
        assert run("verify", target) == 1
        assert run("validate", target) == 1
    assert run("validate", unrelated / "items/q01.yaml") == 1


def test_registry_safety_and_style_read_sources(bank, capsys):
    # Only procedural sheets are scanned as Markdown. Topic YAML remains authoritative.
    WORKSHEET.write_text("10.51.31.9\n10.42.999.10\n")
    edit_yaml(
        FIRST,
        lambda d: d.update(
            stimulus={"blocks": [dict(type="code", text="host=desk-01 user=mvale src=10.42.3.5")]},
            artifacts=["code"],
        ),
    )
    assert check_registry() == safety() == style() == 0
    edit_yaml(
        FIRST,
        lambda d: d.update(
            stem=paragraph("Inez Pike uses 8.8.8.8"),
            options={**d["options"], "B": paragraph("None of the above")},
            explanation=paragraph("A reviewer said so"),
        ),
    )
    for gate, marker in ((check_registry, "exam-1"), (safety, "8.8.8.8"), (style, "reviewer")):
        assert gate() == 1
        output = capsys.readouterr().err
        assert marker in output and str(FIRST) in output
        if gate is style:
            assert "above" in output


def test_checks_real_plan_slots_frq_aliases_and_framework(bank):
    form = load_yaml(Path("blueprints/exam-1.yaml"))
    slot, part = form["slots"][0], form["frq"]["parts"][0]
    items = validated()
    records = items[TOPIC]
    first, second, third = records.values()
    first.update(lo=slot["lo"], fingerprint={**slot["fingerprint"], "concept": "renamed"})
    second.update(lo=part["lo"][0], fingerprint=part["fingerprint"])
    third["fingerprint"].update(task_shape="locate", concept="deadline-pressure")
    third.update(lo="1.1.Z", skill="1.Z")
    errors = []
    check_plans(items, errors)
    output = "\n".join(errors)
    for marker in ("slot 1", " FRQ ", "avoid.mcq Q08", "1.1.Z", "1.Z"):
        assert marker in output


def test_isolation_covers_exam_files_and_packages(bank):
    table = dict(type="table", columns=["Reference"], rows=[["shared exhibit"]])
    edit_yaml(
        FIRST,
        lambda d: d.update(
            stem=paragraph("A request from 10.42.10.9"),
            stimulus={"blocks": [table]},
            artifacts=["table"],
        ),
    )
    topics = validated()
    files = {
        "exams/exam-4/notes.md": "drill-1-1-q01",
        "exams/exam-3/items/q01.yaml": "scenario: study-test-catalog",
        "exams/exam-2/package.json": '{"name":"Mira Vale"}',
        "build/exam-1/package.json": '{"text":"10.42.10.9"}',
        "exams/exam-1/figures/shelf.svg": "<svg>loans.csv</svg>",
        "exams/exam-5/items/q02.yaml": yaml.safe_dump({"stem": [table]}),
    }
    for name, content in files.items():
        path = Path(name)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)
    errors = []
    check_isolation(topics, errors)
    for path in files:
        assert any(path in error for error in errors)
    assert run("study", "drills") == 1 and not WORKSHEET.exists()


def test_exam_packaging_rejects_drill_bank_even_with_exam_ids(bank):
    exam = Path("exams/fixtures/fx-mini")
    shutil.copytree(REPO / exam, exam)
    assert run("validate", ROOT, exam) == 0
    assert run("verify", exam, ROOT) == 0
    assert run("compile", exam, "-o", "build/fx-mini") == 0
    errors = []
    check_isolation(validated(), errors)
    assert not errors
    edit_yaml(exam / "items/q01.yaml", lambda d: d.update(bank="drill"))
    for cmd in ("validate", "verify", "compile"):
        assert run(cmd, exam) == 1


def test_isolation_detects_renamed_svg_by_content(bank):
    figures = TOPIC / "figures"
    figures.mkdir()
    source = figures / "drawing.svg"
    source.write_text('<svg xmlns="http://www.w3.org/2000/svg"><circle r="12"/></svg>')
    edit_yaml(
        FIRST,
        lambda d: d.update(
            stem=[dict(type="figure", src="figures/drawing.svg", alt="Circular outline")],
            artifacts=["figure"],
        ),
    )
    exam = Path("exams/exam-1/figures/renamed.svg")
    exam.parent.mkdir(parents=True)
    shutil.copyfile(source, exam)
    errors = []
    check_isolation(validated(), errors)
    assert any(str(exam) in error and str(source) in error for error in errors)
    exam.write_text('<svg xmlns="http://www.w3.org/2000/svg"><circle r="15"/></svg>')
    errors.clear()
    check_isolation(validated(), errors)
    assert not errors


@pytest.mark.parametrize("run_type", ["em", "code"])
def test_isolation_detects_formatted_markers_in_exam_and_compiled_package(bank, run_type):
    import json

    blocks = paragraph(["See drill-1-", {run_type: "1-q02"}, "."])
    item = Path("exams/exam-1/items/q01.yaml")
    package = Path("build/exam-1/package.json")
    item.parent.mkdir(parents=True)
    package.parent.mkdir(parents=True)
    item.write_text(yaml.safe_dump({"stem": blocks}))
    package.write_text(json.dumps({"section1": {"questions": [{"stem": blocks}]}}))
    errors = []
    check_isolation(validated(), errors)
    for path in [item, package]:
        assert any(str(path) in error and "drill-1-1-q02" in error for error in errors)


@pytest.mark.parametrize(
    "block",
    [
        {"type": "list", "items": ["See drill-1-", "1-q02"]},
        {"type": "table", "columns": ["See drill-1-", "1-q02"], "rows": [["one", "two"]]},
        {"type": "table", "columns": ["one", "two"], "rows": [["See drill-1-", "1-q02"]]},
    ],
)
def test_isolation_does_not_join_separate_segments(bank, block):
    import json

    item = Path("exams/exam-1/items/q01.yaml")
    package = Path("build/exam-1/package.json")
    item.parent.mkdir(parents=True)
    package.parent.mkdir(parents=True)
    item.write_text(yaml.safe_dump({"stem": [block]}))
    package.write_text(json.dumps({"section1": {"questions": [{"stem": [block]}]}}))
    errors = []
    check_isolation(validated(), errors)
    assert not errors


@pytest.mark.parametrize(
    "block",
    [
        {"type": "paragraph", "text": ["See drill-1-", "1-q02"]},
        {"type": "list", "items": [["See drill-1-", "1-q02"]]},
        {"type": "table", "columns": ["one"], "rows": [[["See drill-1-", "1-q02"]]]},
    ],
)
def test_isolation_joins_adjacent_plain_runs_in_one_segment(bank, block):
    path = Path("exams/exam-1/items/q01.yaml")
    path.parent.mkdir(parents=True)
    path.write_text(yaml.safe_dump({"stem": [block]}))
    errors = []
    check_isolation(validated(), errors)
    assert any("drill-1-1-q02" in error for error in errors)
