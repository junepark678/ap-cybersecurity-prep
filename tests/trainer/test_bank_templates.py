"""Templates in the content tools: what check, lock, solves and compile make of their variants."""

from __future__ import annotations

import json
import re

import pytest
import yaml
from apcy.trainer import cli, review, templates
from apcy.trainer import template as engine
from apcy.trainer.compile import compile_packs, payload
from apcy.trainer.load import load
from conftest import Tree, make_item

SKILL = "sat-m-a-01"
MODULE = "sat_math/seeded.py"

# Four choices around n + 7. Its variants differ by one number only.
SOURCE = """
import re

from apcy.trainer.template import Choices, Draft, Option, Template, paragraph, plain_text

SKILL = {skill!r}


def draw(rng, level):
    n = rng.randint(10, 10**6)
    options = tuple(
        Option(str(n + k), f"That adds {{k}} to the number.", k == 7) for k in (6, 7, 8, 9)
    )
    note = {odd!r} if n % 2 else ""
    question = f"What do {{n}} and 7 add up to?" if {two} and n % 3 else f"What is {{n}} plus 7?"
    return Draft(
        [paragraph(question)],
        Choices(options),
        [paragraph(f"Adding gives the sum. {{note}}")],
    )


def solve(q):
    value = int(re.search(r"\\d+", plain_text(q.stem))[0]) + 7
    value += 1 if {wrong} and value % 5 == 0 else 0
    return next(ident for ident, content in q.options if plain_text(content) == str(value))


TEMPLATES = [
    Template(
        "t1", {version}, ("easy", "medium"), draw, solve,
        author="sonnet-5.6", lo={lo!r}, code={code!r},
    )
]
"""


def source(
    skill: str = SKILL,
    *,
    odd: str = "",  # added to the explanation of the variants that draw an odd number
    version: int = 1,
    wrong: bool = False,  # the solver disagrees with some variants
    two: bool = False,  # each level asks its question in two forms
    lo: tuple[str, ...] = (),
    code: str | None = None,
) -> str:
    return SOURCE.format(
        skill=skill, odd=odd, version=version, wrong=wrong, two=two, lo=lo, code=code
    )


def chosen(tree: Tree, skill: str = SKILL) -> list[str]:
    """The items on the skill's solve sheet."""
    bank, _ = load(tree.root)
    return [
        entry["item"] for entry in yaml.safe_load(review.solve_sheet(bank.skills[skill]))["items"]
    ]


def test_a_failing_template_is_a_named_problem_and_the_rest_is_checked(
    tree: Tree, monkeypatch: pytest.MonkeyPatch
) -> None:
    builds, real = [], engine.build
    monkeypatch.setattr(engine, "build", lambda *a, **k: builds.append(1) or real(*a, **k))
    tree.template(MODULE, source(wrong=True))
    tree.template("sat_math/unreadable.py", "raise RuntimeError('seeded')\n")
    tree.items("bc-u3-chain", [make_item("bc-u3-chain")])

    problems = tree.problems()
    named = rf"{SKILL}: template {SKILL} t1 (easy|medium) variant \d+: "
    assert any(re.search(named, line) for line in problems), problems
    assert any("template sat_math/unreadable.py" in p and "seeded" in p for p in problems)
    assert any(p.startswith("trainer/content/bc/bc-u3-chain/lock.json: ") for p in problems)
    # A failed template gives no variants, so nothing asks for its lock or its solves.
    assert not any(f"{SKILL}/lock.json" in p or f"{SKILL}/review.yaml" in p for p in problems)
    assert compile_packs(tree.root, tree.root / "dist").problems
    assert builds == [1]


def test_lock_leaves_the_file_of_a_skill_whose_template_fails(
    tree: Tree, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    tree.items(SKILL, [make_item(SKILL)])
    tree.template(MODULE, source())
    monkeypatch.chdir(tree.root)
    assert cli.main(["lock", SKILL]) == 0
    path = tree.directory(SKILL) / "lock.json"
    locked = path.read_bytes()
    assert set(json.loads(locked)["templates"]) == {"t1"}

    tree.template(MODULE, source(wrong=True))
    capsys.readouterr()
    assert cli.main(["lock", SKILL]) == 1
    printed = capsys.readouterr()
    assert "not locked: fix the failing templates first" in printed.out + printed.err
    assert path.read_bytes() == locked


def test_a_template_is_locked_and_a_change_needs_a_new_version(tree: Tree) -> None:
    tree.template(MODULE, source())
    assert any("lock.json: 1 entries are missing or out of date (t1)" in p for p in tree.problems())
    assert tree.lock(SKILL) == []
    path = tree.directory(SKILL) / "lock.json"
    row = json.loads(path.read_text())["templates"]["t1"]
    assert (row["version"], row["count"], len(row["digest"])) == (1, 2 * engine.COUNT, 64)

    tree.template(MODULE, source(odd="Check the sum."))
    refused = f"{SKILL}-t1: output changed; raise VERSION above 1"
    assert any(refused in p for p in tree.problems(SKILL))
    assert any(refused in p for p in tree.lock(SKILL))

    tree.template(MODULE, source(odd="Check the sum.", version=2))
    assert any("missing or out of date (t1)" in p for p in tree.problems(SKILL))
    assert tree.lock(SKILL) == []
    assert json.loads(path.read_text())["templates"]["t1"]["version"] == 2


def test_one_variant_of_each_level_needs_an_independent_solve(tree: Tree) -> None:
    tree.template(MODULE, source())
    assert tree.lock(SKILL) == []
    first = chosen(tree)
    assert [ident.rsplit("-", 1)[0] for ident in first] == [f"{SKILL}-t1e", f"{SKILL}-t1m"]
    assert chosen(tree) == first
    unsolved = "2 items with no blind solve of the current question and key"
    assert any(f"{SKILL}/review.yaml: {unsolved}" in p for p in tree.problems(SKILL))

    refused = tree.solve(SKILL, "sonnet-5.6")
    assert len(refused) == 2 and all("shares the author's model line" in p for p in refused)

    # A solver that cannot answer disagrees with the key, which needs a ruling.
    assert tree.solve(SKILL, answer=None, note="cannot tell") == []
    assert chosen(tree) == []
    assert sum("there is no ruling" in p for p in tree.problems(SKILL)) == 2
    path = tree.directory(SKILL) / "review.yaml"
    document = yaml.safe_load(path.read_text())
    assert [(row["item"], row["rev"]) for row in document["reviews"]] == [(i, 1) for i in first]
    for row in document["reviews"]:
        row["ruling"] = {"by": "fable-5", "verdict": "keep", "why": "The sum is the only value."}
    path.write_text(yaml.safe_dump(document, sort_keys=False))
    assert tree.problems(SKILL) == []

    # The same questions under a new version are asked again.
    tree.template(MODULE, source(version=2))
    assert tree.lock(SKILL) == []
    assert len(chosen(tree)) == 2
    assert any(unsolved in p for p in tree.problems(SKILL))
    assert tree.solve(SKILL) == []
    assert tree.problems(SKILL) == []


def test_each_question_a_level_asks_gets_its_own_solve(tree: Tree) -> None:
    tree.template(MODULE, source(two=True))
    assert tree.lock(SKILL) == []
    built = {item["id"]: item["stem"][0]["text"] for item in templates.variants(SKILL)}
    asked = [(ident.rsplit("-", 1)[0], built[ident].split()[1]) for ident in chosen(tree)]
    assert sorted(asked) == [
        (f"{SKILL}-t1{level}", word) for level in "em" for word in ("do", "is")
    ]
    assert tree.solve(SKILL) == []
    assert tree.problems(SKILL) == []


def test_variants_compile_into_the_pack_of_their_skill_the_same_way_twice(tree: Tree) -> None:
    tree.template(MODULE, source())
    tree.finish(SKILL)
    outputs = []
    for name in ("first", "second"):
        assert compile_packs(tree.root, tree.root / name).problems == []
        outputs.append({p.name: p.read_bytes() for p in (tree.root / name).rglob("*.js")})
    assert outputs[0] == outputs[1]

    (pack,) = (name for name in outputs[0] if name != "index.js")
    items = payload(outputs[0][pack])["items"]
    assert len(items) == 2 * engine.COUNT
    assert {json.dumps(item["check"], sort_keys=True) for item in items} == {
        '{"hook": "sat_math.seeded:t1", "kind": "machine"}'
    }
    assert items[0]["origin"] == {"kind": "authored", "author": "sonnet-5.6"}
    pools = payload(outputs[0]["index.js"])["pools"][SKILL]
    assert [(entry["id"], entry["n"]) for entry in pools] == [
        (f"{SKILL}-t1e", engine.COUNT),
        (f"{SKILL}-t1m", engine.COUNT),
    ]


@pytest.mark.parametrize(
    ("skill", "fault", "message"),
    [
        (SKILL, "Option B leaves out the seven.", "refers to an option by letter or position"),
        (SKILL, "Ask Microsoft about it.", "Microsoft"),
        (SKILL, "Write to 8.8.8.8 about it.", "8.8.8.8"),
        ("cy-1-1", "A reviewer read this.", "contains production word 'reviewer'"),
    ],
)
def test_text_rules_read_every_variant(tree: Tree, skill: str, fault: str, message: str) -> None:
    cyber = {"lo": ("1.1.A",), "code": "2.A"} if skill.startswith("cy-") else {}
    path = "cy/seeded.py" if cyber else MODULE
    tree.template(path, source(skill, odd=fault, **cyber))
    problems = tree.problems(skill)
    built = templates.variants(skill)
    faulty = {item["id"] for item in built if fault in item["explanation"][0]["text"]}
    found = (re.search(rf"{skill}-t1[em]-\d{{3}}", line) for line in problems if message in line)
    assert {match[0] for match in found if match} == faulty
    assert any(not ident.endswith("-001") for ident in faulty)
