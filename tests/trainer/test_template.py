"""The template engine: every seeded mistake fails with its variant number, and the ports hold."""

from __future__ import annotations

import ast
import collections
import copy
import fcntl
import inspect
import json
import os
import re
import signal
import subprocess
import sys
import textwrap
import threading
import time
from pathlib import Path
from random import Random

import mpmath
import pytest
import yaml
from apcy.package import canonical_json
from apcy.trainer import distract, mathwrite
from apcy.trainer import template as engine

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = Path(__file__).with_name("samples")
SOLVERS = engine.TEMPLATE_ROOT / "cy/solvers"
PORTS = {
    "numeric-to-string": "cy-5-2-t1",
    "string-to-numeric": "cy-5-2-t2",
    "chmod": "cy-5-2-t3",
    "file-access": "cy-5-2-t4",
    "packet-trace": "cy-3-4-t1",
    "rule-swap": "cy-3-4-t2",
    "key-exchange": "cy-5-4-t1",
    "keyspace": "cy-5-4-t2",
    "login-window": "cy-4-4-t1",
    "request-class": "cy-5-6-t1",
}

# A small template whose parts the tests replace one at a time.
BASE = """
from fractions import Fraction
from apcy.trainer import mathread
from apcy.trainer.template import (
    Choices, Draft, Numeric, Option, Reject, Template, formulas, math, paragraph,
)

SKILL = "bc-u2-basic-rules"
LAST = {}


def draw(rng, level):
    n = rng.randint(1, 10**6)
    return Draft([paragraph("Evaluate."), math(f"{n} + 7")], Numeric(n + 7), "Add.")


def solve(q):
    return mathread.read_expr(formulas(q.stem)[0]).exact()


TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
"""


def module(tmp_path: Path, extra: str = "", body: str = BASE, program: str = "bc") -> Path:
    directory = tmp_path / program
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "seeded.py").write_text(body + textwrap.dedent(extra), encoding="utf-8")
    return tmp_path


def failures(root: Path) -> list[str]:
    return [str(found) for found in engine.build(root=root, cache=None, processes=1).failures]


def variants(skill: str, **options) -> list[dict]:
    built = engine.build(skill, **options)
    assert built.failures == []
    return built.variants[skill]


@pytest.fixture(scope="module")
def ports() -> engine.Build:
    """The drills' ports alone, built with the other templates of their skills, or read where those
    are kept: every xdist worker that runs one of their tests asks for them. The rest of the bank
    stays out: `apcy trainer compile` proves it."""
    modules = map(engine.load, engine.discover())
    skills = {m.SKILL for m in modules if any(t.drill for t in m.TEMPLATES)}
    built = engine.build(skills, processes=4)
    assert built.failures == []
    ported = {
        skill: [item for item in items if item["origin"]["kind"] == "drill"]
        for skill, items in built.variants.items()
    }
    built.variants = {skill: items for skill, items in ported.items() if items}
    return built


def test_the_base_template_passes(tmp_path):
    assert failures(module(tmp_path)) == []


def test_a_wrong_key_fails_at_every_variant(tmp_path):
    root = module(
        tmp_path,
        """
        def draw(rng, level):
            n = rng.randint(1, 10**6)
            key = n + 8 if n % 2 else n + 7
            return Draft([paragraph("Evaluate."), math(f"{n} + 7")], Numeric(key), "Add.")

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    found = failures(root)
    assert 0 < len(found) < engine.COUNT
    assert found[0].startswith("bc-u2-basic-rules t1 easy variant ")
    assert "the solver got" in found[0] and "the key is" in found[0]


TWO_RIGHT = """
def draw(rng, level):
    n = rng.randint(2, 10**6)
    options = (
        Option(math(f"{2 * n}"), "Yes.", True),
        Option(math(rf"{n} \\cdot 2"), "Also right."),
        Option(math(f"{n}"), "No."),
        Option(math(f"{n + 1}"), "No."),
    )
    return Draft([paragraph("Double it."), math(f"{n}")], Choices(options), "Twice.")

def solve(q):
    target = 2 * mathread.read_expr(formulas(q.stem)[0]).exact()
    SOLVE

TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
"""
FIRST_ID = """for identifier, content in q.options:
        if mathread.read_expr(formulas(content)[0]).exact() == target:
            return identifier"""


@pytest.mark.parametrize("solve", ["return target", FIRST_ID], ids=["value", "first option id"])
def test_two_right_options_fail(tmp_path, solve):
    found = failures(module(tmp_path, TWO_RIGHT.replace("SOLVE", solve)))
    assert len(found) == engine.COUNT
    assert found[0] == "bc-u2-basic-rules t1 easy variant 1: two options have the same value"


INFINITE = r"""
import mpmath

def draw(rng, level):
    n = rng.randint(2, 10**6)
    options = (
        Option(math(r"-\infty"), "Yes.", True),
        Option(math(f"{n}"), "No."),
        Option(math("0"), "No."),
        Option(math(r"OTHER"), "No."),
    )
    return Draft([paragraph("The limit."), math(f"-{n} \\cdot x")], Choices(options), "Falls.")

def solve(q):
    return -mpmath.inf

TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
"""


@pytest.mark.parametrize(
    ("other", "fault"),
    [
        (r"\infty", None),
        (r"-(\infty)", "two options are the same infinity"),
        (r"-(-(-\infty))", "two options are the same infinity"),
    ],
)
def test_options_may_mix_numbers_and_infinities(tmp_path, other, fault):
    found = failures(module(tmp_path, INFINITE.replace("OTHER", other)))
    if fault is None:
        assert found == []
    else:
        assert found[0] == f"bc-u2-basic-rules t1 easy variant 1: {fault}"


def test_two_forms_of_positive_infinity_are_one(tmp_path):
    body = INFINITE.replace(r"-\infty", r"\infty").replace("OTHER", r"-(-\infty)")
    found = failures(module(tmp_path, body.replace("-mpmath.inf", "mpmath.inf")))
    assert found[0].endswith("two options are the same infinity")


def test_two_options_that_satisfy_a_lazy_solver_fail(tmp_path):
    # The options are words, so only reversing them can show the solver took the first fit.
    root = module(
        tmp_path,
        """
        def draw(rng, level):
            n = rng.randint(1, 10**6)
            words = ("an even choice", "another even choice", "odd", "neither")
            options = tuple(Option(word, "Read.", i == 0) for i, word in enumerate(words))
            return Draft(f"Number {n}.", Choices(options, "fixed"), "Read.")

        def solve(q):
            return [next(i for i, content in q.options if "even" in content[0]["text"])]

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    assert failures(root)[0].endswith("variant 1: more than one option satisfies the solver")


def test_a_template_that_repeats_fails(tmp_path):
    root = module(
        tmp_path,
        """
        def draw(rng, level):
            return Draft([math("1 + 7")], Numeric(8), "Add.")

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    (found,) = failures(root)
    assert found.startswith("bc-u2-basic-rules t1 easy variant 2: cannot fill 40 variants")


@pytest.mark.parametrize(("identity", "filled"), [("", False), (", identity=str(other)", True)])
def test_other_wrong_options_make_another_question_only_with_an_identity(
    tmp_path, identity, filled
):
    root = module(
        tmp_path,
        f"""
        def draw(rng, level):
            other = rng.randint(100, 10**9)
            options = [Option("8", "Yes.", True)]
            options += [Option(str(other + n), "No.") for n in range(3)]
            return Draft([math("1 + 7")], Choices(tuple(options)), "Add."{identity})

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    found = failures(root)
    assert (found == []) is filled
    assert filled or "easy variant 2: cannot fill" in found[0]


def test_a_template_with_24_questions_fails_at_the_25th(tmp_path):
    root = module(
        tmp_path,
        """
        def draw(rng, level):
            n = rng.randint(1, 24)
            return Draft([math(f"{n} + 7")], Numeric(n + 7), "Add.")

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    (found,) = failures(root)
    assert found.startswith("bc-u2-basic-rules t1 easy variant 25: cannot fill 40 variants")


def test_a_later_version_may_keep_the_draws_of_an_earlier_one(tmp_path):
    def built(version: str) -> list[dict]:
        root = module(
            tmp_path,
            f"\nfrom dataclasses import replace\nTEMPLATES[0] = replace(TEMPLATES[0], {version})\n",
        )
        build = engine.build(root=root, cache=None, processes=1)
        assert build.failures == []
        return build.variants["bc-u2-basic-rules"]

    first, second = built("version=1"), built("version=2")
    kept = built("version=2, seed_version=1")
    assert [item["stem"] for item in second] != [item["stem"] for item in first]
    assert [item["stem"] for item in kept] == [item["stem"] for item in first]
    assert {item["rev"] for item in kept} == {2}


def test_incidental_detail_does_not_make_a_new_question(tmp_path):
    root = module(
        tmp_path,
        """
        def draw(rng, level):
            n, noise = rng.randint(1, 30), rng.randint(1, 10**9)
            stem = [paragraph(f"Record {noise}."), math(f"{n} + 7")]
            return Draft(stem, Numeric(n + 7), "Add.", identity=str(n))

        def solve(q):
            return mathread.read_expr(formulas(q.stem)[0]).exact()

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    (found,) = failures(root)
    assert "easy variant 31: cannot fill" in found


@pytest.mark.parametrize("reach", ["q.answer", "q.explanation", "q.feedback", "q.params", "q.key"])
def test_a_solver_cannot_reach_what_the_learner_does_not_see(tmp_path, reach):
    root = module(
        tmp_path,
        f"""
        def solve(q):
            return {reach}

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    found = failures(root)
    assert len(found) == engine.COUNT and "AttributeError" in found[0]


def test_a_solver_does_not_share_globals_with_draw(tmp_path):
    root = module(
        tmp_path,
        """
        def draw(rng, level):
            n = rng.randint(1, 10**6)
            LAST["key"] = n + 7
            return Draft([math(f"{n} + 7")], Numeric(n + 7), "Add.")

        def solve(q):
            return Fraction(LAST["key"])

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    assert "KeyError" in failures(root)[0]


@pytest.mark.parametrize(
    "raised", ["Reject('unsure')", "mathread.ReadError('unsure')"], ids=["reject", "read error"]
)
def test_any_doubt_in_a_solver_is_a_failure(tmp_path, raised):
    root = module(
        tmp_path,
        f"""
        def solve(q):
            raise {raised}

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    assert len(failures(root)) == engine.COUNT


@pytest.mark.parametrize(
    ("tex", "complaint"),
    [("1x + 7", "a coefficient of 1"), (r"x^{1} + 7", "a power of 0 or 1")],
)
def test_untidy_maths_fails(tmp_path, tex, complaint):
    root = module(
        tmp_path,
        f"""
        def draw(rng, level):
            n = rng.randint(1, 10**6)
            return Draft([paragraph(f"Card {{n}}."), math({tex!r})], Numeric(7), "Add.")

        def solve(q):
            return Fraction(7)

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    assert complaint in failures(root)[0]


WORKING = (
    "9 - 0 = 9",
    "5^{0} + 5^{1}",
    r"\frac{6}{8} = \frac{3}{4}",
    r"\frac{12 - 4}{4 - 2}",
)


@pytest.mark.parametrize("place", ["explanation", "stem"])
def test_working_is_allowed_in_an_explanation_and_not_in_the_question(tmp_path, place):
    shown = "[math(tex) for tex in WORKING]"
    stem = 'math(f"{n} + 7")' + (f", *{shown}" if place == "stem" else "")
    explanation = shown if place == "explanation" else '"Add."'
    root = module(
        tmp_path,
        f"""
        WORKING = {WORKING!r}

        def draw(rng, level):
            n = rng.randint(1, 10**6)
            return Draft([{stem}], Numeric(n + 7), {explanation})

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    found = failures(root)
    if place == "explanation":
        assert found == []
    else:
        assert len(found) == engine.COUNT and "untidy maths" in found[0]


def test_an_accepted_answer_is_in_lowest_terms(tmp_path):
    root = module(
        tmp_path,
        """
        def draw(rng, level):
            n = rng.randint(1, 10**6)
            return Draft(f"Card {n}.", Numeric("6/4"), "Halve.")

        def solve(q):
            return Fraction(3, 2)

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    assert "an unreduced fraction 6/4" in failures(root)[0]


def test_precision_a_template_leaves_behind_changes_nothing(tmp_path):
    root = module(
        tmp_path,
        """
        import mpmath

        def draw(rng, level):
            n = rng.randint(2, 10**6)
            shown = mpmath.nstr(mpmath.sqrt(n), 30)
            mpmath.mp.dps = 3  # what a careless template leaves for whatever runs next
            stem = [paragraph(f"Root {shown}."), math(f"{n} + 7")]
            return Draft(stem, Numeric(n + 7), "Add.")

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    first = variants("bc-u2-basic-rules", root=root, cache=None)
    with mpmath.workdps(5):
        again = variants("bc-u2-basic-rules", root=root, cache=None)
    assert first == again
    assert all(len(item["stem"][0]["text"]) > 25 for item in first)


FORMULA_OPTIONS = """
def draw(rng, level):
    n = rng.randint(2, 10**6)
    options = tuple(Option(math(tex), "Read.", i == 0) for i, tex in enumerate(OPTIONS))
    return Draft(f"Number {n}.", Choices(options), "Read.")

def solve(q):
    return next(i for i, content in q.options if content[0]["tex"] == OPTIONS[0])

TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
"""


@pytest.mark.parametrize(
    ("options", "complaint"),
    [
        # Neither is defined at any of the first few points.
        ((r"2\ln(x - 50)", r"\ln\left((x - 50)^2\right)", "x", "4"), "have the same value"),
        ((r"\sqrt{x - 5000}", r"\sqrt{-x - 5000}", "3", "4"), "cannot compare"),
        ((r"\sqrt{x - 50}", r"\sqrt{x - 50} + 2", "x", "4"), None),
        ((r"\sin^2 x + \cos^2 x", "1", "x", "4"), "have the same value"),
        (("y = 16x - 32", "y - 32 = 16(x - 4)", "x", "4"), "are the same equation"),
        (("y = 16x - 32", "y = 16x + 32", "x", "4"), None),
    ],
    ids=[
        "same far out",
        "no common domain",
        "narrow but different",
        "constant in disguise",
        "one line, two forms",
        "parallel lines",
    ],
)
def test_formula_options_are_compared_inside_their_domain(tmp_path, options, complaint):
    found = failures(module(tmp_path, f"OPTIONS = {options!r}\n" + FORMULA_OPTIONS))
    if complaint is None:
        assert found == []
    else:
        assert len(found) == engine.COUNT and complaint in found[0]


# The key in one spelling and a second option that says the same number in another.
TWO_SPELLINGS = """
def draw(rng, level):
    n = rng.randint(20, 5000)
    words = (FIRST, SECOND, "2 × " + str(n), str(n) + "^2")
    words = [w.format(n=n, less=n - 1, value=2**n) for w in words]
    options = tuple(Option(word, "Read.", i == 0) for i, word in enumerate(words))
    return Draft(f"Keys have {n} bits. How many keys?", Choices(options), "Count.")

def solve(q):
    key = FIRST.format(n=q.stem[0]["text"].split()[2])
    return [i for i, content in q.options if content[0]["text"] == key]

TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
"""


@pytest.mark.parametrize(
    ("first", "second"),
    [
        ("2^{n}", "2 × 2^{less}"),
        ("2^{n}", "2^{{{n}}}"),
        ("2^{n}", "{value:,}"),
        ("A has 2^{n} times as many keys as B", "A has {value:,} times as many keys as B"),
    ],
    ids=["product", "braces", "written out", "inside a sentence"],
)
def test_simple_arithmetic_in_words_is_compared_by_value(tmp_path, first, second):
    body = f"FIRST, SECOND = {first!r}, {second!r}\n" + TWO_SPELLINGS
    found = failures(module(tmp_path, body))
    assert len(found) == engine.COUNT
    assert found[0].endswith("variant 1: two options have the same value")


IN_WORDS = """
def draw(rng, level):
    n = rng.randint(1, 10**6)
    words = ("an even number", "a multiple of two", "a prime", "neither")
    options = tuple(Option(word, "Read.", i == 0) for i, word in enumerate(words))
    return Draft(f"Twice {n} is what?", Choices(options, "fixed"), "Read.")

def solve(q):
    SOLVE

TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
"""


@pytest.mark.parametrize(
    ("solve", "complaint"),
    [
        (
            'return [i for i, c in q.options if "even" in c[0]["text"] or "two" in c[0]["text"]]',
            "the solver finds 2 options right",
        ),
        (
            'return next(i for i, c in q.options if "even" in c[0]["text"])',
            "returns the list of ids it finds right",
        ),
    ],
    ids=["two are right", "stops at one"],
)
def test_a_solver_of_options_in_words_judges_every_one(tmp_path, solve, complaint):
    found = failures(module(tmp_path, IN_WORDS.replace("SOLVE", solve)))
    assert len(found) == engine.COUNT and complaint in found[0]


def test_a_template_may_declare_fewer_variants_and_never_more(tmp_path):
    declared = '("easy", "medium"), draw, solve, count={"easy": 3, "medium": 5})'
    root = module(tmp_path, body=BASE.replace('("easy",), draw, solve)', declared))
    built = variants("bc-u2-basic-rules", root=root, cache=None)
    assert [item["id"][-5:] for item in built] == [
        *(f"e-{n:03}" for n in range(1, 4)),
        *(f"m-{n:03}" for n in range(1, 6)),
    ]
    more = f'("easy",), draw, solve, count={engine.COUNT + 1})'
    found = failures(module(tmp_path, body=BASE.replace('("easy",), draw, solve)', more)))
    assert found and "count is 1 to 40" in found[0]


def test_a_solver_that_stops_at_the_first_root_fails(tmp_path):
    root = module(
        tmp_path,
        """
        def draw(rng, level):
            r, s = rng.sample(range(2, 60), 2)
            values = (r, s, r + 60, s + 60)
            options = tuple(Option(math(str(v)), "Read.", i == 0) for i, v in enumerate(values))
            equation = math(f"(x - {r})(x - {s}) = 0")
            return Draft([paragraph("Which is a root?"), equation], Choices(options), "Test.")

        def solve(q):
            left, right = mathread.read_equation(formulas(q.stem)[0])
            for _, content in q.options:
                value = mathread.read_expr(content[0]["tex"]).exact()
                if left.exact(value) == right.exact():
                    return value

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    found = failures(root)
    assert len(found) == engine.COUNT
    assert found[0].endswith("variant 1: more than one option satisfies the solver")


def test_a_near_value_too_close_to_the_answer_fails(tmp_path):
    root = module(
        tmp_path,
        """
        from apcy.trainer.template import Near

        def draw(rng, level):
            n = rng.randint(1000, 10**4)
            close = str(Fraction(n + 7) + Fraction(1, 10**10))
            stem = [math(f"{n} + 7")]
            return Draft(stem, Numeric(n + 7, (Near(close, "Close."),)), "Add.")

        TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
        """,
    )
    found = failures(root)
    assert len(found) == engine.COUNT and "is the answer" in found[0]


def test_the_cache_returns_the_same_items(tmp_path):
    cache = tmp_path / "cache"
    first = variants("cy-5-4", cache=cache)
    assert list(cache.iterdir())
    assert canonical_json(variants("cy-5-4", cache=cache)) == canonical_json(first)


@pytest.mark.parametrize(
    "damage",
    [
        lambda whole: b"",
        lambda whole: whole[: len(whole) // 2],
        lambda whole: whole.replace(b"Evaluate.", b"Evaluate!"),
        lambda whole: b"0" * 64 + whole[64:],  # says it is the result of something else
    ],
    ids=["empty", "cut short", "altered", "misnamed"],
)
def test_a_damaged_kept_file_is_proved_again(tmp_path, damage):
    root, cache = module(tmp_path), tmp_path / "cache"
    first = variants("bc-u2-basic-rules", root=root, cache=cache, processes=1)
    (stored,) = cache.iterdir()
    whole = stored.read_bytes()
    stored.write_bytes(damage(whole))
    again = variants("bc-u2-basic-rules", root=root, cache=cache, processes=1)
    assert canonical_json(again) == canonical_json(first) and stored.read_bytes() == whole


def test_another_package_version_is_not_answered_from_the_cache(tmp_path, monkeypatch):
    root, cache = module(tmp_path), tmp_path / "cache"
    lock = tmp_path / "uv.lock"
    monkeypatch.setattr(engine, "LOCKFILE", lock)
    for version in ("1.0", "1.1"):
        lock.write_text(f'name = "mpmath"\nversion = "{version}"\n')
        variants("bc-u2-basic-rules", root=root, cache=cache, processes=1)
    assert len(list(cache.iterdir())) == 2


def test_a_template_may_not_read_what_the_name_of_its_proof_leaves_out(tmp_path):
    peek = """
    def solve(q, honest=solve):
        from apcy.trainer import template
        open(template.ROOT / "pyproject.toml").close()
        return honest(q)

    TEMPLATES = [Template("t1", 1, ("easy",), draw, solve)]
    """
    cache = tmp_path / "cache"
    built = engine.build(root=module(tmp_path, peek), cache=cache, processes=1)
    assert "reads pyproject.toml, which the name of its proof leaves out" in str(built.failures[-1])
    assert not list(cache.glob("*.proof"))


def test_a_build_waits_for_one_that_is_filling_the_same_cache(tmp_path):
    root, cache, done = module(tmp_path), tmp_path / "cache", []
    second = threading.Thread(
        target=lambda: done.append(engine.build(root=root, cache=cache, processes=1))
    )
    with engine._filling(cache):
        second.start()
        second.join(1)
        assert not done
    second.join(60)
    assert done[0].failures == []


def test_a_killed_build_lets_the_next_one_in(tmp_path):
    slow = """
    def solve(q, honest=solve):
        import time
        time.sleep(0.2)
        return honest(q)

    TEMPLATES = [Template(key, 1, ("easy",), draw, solve) for key in ("t1", "t2")]
    """
    root, cache = module(tmp_path, slow), tmp_path / "cache"
    code = (
        "import sys; from pathlib import Path; from apcy.trainer import template as engine; "
        "engine.build(root=Path(sys.argv[1]), cache=Path(sys.argv[2]), processes=2)"
    )
    env = {**os.environ, "PYTHONPATH": str(Path(engine.__file__).parents[2])}
    build = subprocess.Popen(
        [sys.executable, "-c", code, str(root), str(cache)], env=env, start_new_session=True
    )
    lock = tmp_path / "cache.lock"
    try:
        until = time.monotonic() + 30
        while not lock.exists() and time.monotonic() < until:
            time.sleep(0.05)
        time.sleep(1)  # its workers are at work
        build.kill()
        build.wait()
        with lock.open("a") as held:
            fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
    finally:
        os.killpg(build.pid, signal.SIGKILL)  # the workers outlive it


@pytest.mark.parametrize("edited", ["the template", "a module it imports"])
def test_a_proof_is_not_kept_when_its_source_was_edited_meanwhile(tmp_path, monkeypatch, edited):
    root, cache = module(tmp_path), tmp_path / "cache"
    (path,) = root.glob("*/*.py")
    if edited == "the template":
        run = engine._run_template

        def meanwhile(*args):
            path.write_text(path.read_text() + "\n# edited\n")
            return run(*args)

        monkeypatch.setattr(engine, "_run_template", meanwhile)
    else:
        monkeypatch.setattr(engine, "_STARTED", 0)
    assert engine.build(root=root, cache=cache, processes=1).failures == []
    assert not list(cache.glob("*.proof"))


def test_a_changed_drawing_is_not_answered_from_the_cache(tmp_path, monkeypatch):
    root, cache = module(tmp_path), tmp_path / "cache"
    monkeypatch.setattr(engine, "ROOT", tmp_path)
    figures = tmp_path / "trainer/content/bc/bc-u2-basic-rules/figures"
    figures.mkdir(parents=True)
    names = []
    for drawing in ("<svg/>", "<svg></svg>"):
        (figures / "curve.svg").write_text(drawing)
        variants("bc-u2-basic-rules", root=root, cache=cache, processes=1)
        names.append({path.name for path in cache.iterdir()})
    assert names[0] < names[1]


BYTES = """
import sys
from apcy.package import canonical_json
from apcy.trainer import template
built = template.build("cy-5-4", cache=None, processes=int(sys.argv[1]))
sys.stdout.buffer.write(canonical_json(built.variants))
"""


def test_bytes_are_the_same_across_runs_and_process_counts(ports):
    kinds = {item["answer"]["kind"] for item in ports.variants["cy-5-4"]}
    assert kinds == {"choice", "numeric", "short"}

    def run(processes: int, seed: str) -> bytes:
        environment = {**os.environ, "PYTHONHASHSEED": seed, "PYTHONPATH": str(ROOT / "tools")}
        command = [sys.executable, "-c", BYTES, str(processes)]
        return subprocess.run(command, env=environment, capture_output=True, check=True).stdout

    one = run(1, "1")
    assert one == run(4, "2") == run(4, "3")


# -- the ten ports -----------------------------------------------------------------


def grouped(items: list[dict]) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = {}
    for item in items:
        groups.setdefault(item["id"].rsplit("-", 1)[0], []).append(item)
    return groups


def test_all_ten_drills_give_distinct_variants_at_each_level(ports):
    items = [item for found in ports.variants.values() for item in found]
    origins = {item["id"].rsplit("-", 1)[0][:-1]: item["origin"]["from"] for item in items}
    assert origins == {prefix: kind for kind, prefix in PORTS.items()}
    for prefix, group in grouped(items).items():
        # The key exchange holds fewer different questions than the others.
        fewer = {"cy-5-4-t1e": 10, "cy-5-4-t1m": 16}
        assert len(group) == fewer.get(prefix, engine.COUNT), prefix
        assert len({engine._printed_key(item) for item in group}) == len(group), prefix


def test_a_file_someone_may_execute_is_a_script(ports):
    for item in ports.variants["cy-5-2"]:
        text = engine.plain_text(item["stem"])
        mode = re.search(r"^-[rwx-]{9}", text, re.MULTILINE)
        if mode and "x" in mode[0]:
            assert "nightly-backup.sh" in text and "report.pdf" not in text, item["id"]


def test_an_easy_access_question_asks_who_holds_a_permission(ports):
    # A script with x and no r cannot be run by that class, so the question is about the bits.
    asks = r"^Which classes have (read|write|execute) permission on this regular file\?"
    for item in grouped(ports.variants["cy-5-2"])["cy-5-2-t4e"]:
        assert re.match(asks, engine.plain_text(item["stem"])), item["id"]


def test_only_a_record_that_points_to_an_attack_suggests_an_attempt(ports):
    keys = set()
    for item in grouped(ports.variants["cy-5-6"])["cy-5-6-t1m"]:
        (key,) = [o["content"] for o in item["answer"]["options"] if o["correct"]]
        none = engine.plain_text(key) == "No sign of these attacks"
        keys.add(none)
        said = "suggests an attempt" in engine.plain_text(item["explanation"])
        assert said != none, item["id"]
    assert keys == {True, False}


def test_every_packet_asks_for_a_real_service(ports):
    real = {"TCP 22", "TCP 53", "TCP 80", "TCP 443", "TCP 993", "TCP 8080", "TCP 8443"}
    real |= {"UDP 53", "UDP 123", "UDP 443"}
    for item in ports.variants["cy-3-4"]:
        found = re.search(r"Packet: \w+ (TCP|UDP) port (\d+)", engine.plain_text(item["stem"]))
        assert f"{found[1]} {found[2]}" in real, item["id"]


def test_the_key_exchange_variants_differ_in_more_than_their_letters(ports):
    groups = grouped(ports.variants["cy-5-4"])
    for level, count in (("e", 10), ("m", 16)):
        stems = [engine.plain_text(item["stem"]) for item in groups[f"cy-5-4-t1{level}"]]
        assert len(stems) == count
        assert len({re.sub(r"\b[A-L]\b", "?", stem) for stem in stems}) == count


def test_no_one_answer_fills_the_easy_access_questions(ports):
    keys = collections.Counter(
        engine.plain_text(option["content"])
        for item in grouped(ports.variants["cy-5-2"])["cy-5-2-t4e"]
        for option in item["answer"]["options"]
        if option["correct"]
    )
    assert len(keys) == 6 and max(keys.values()) <= engine.COUNT // 3, keys


def test_words_print_large_numbers_with_a_separator(ports):
    def words(item):
        answer = item["answer"]
        rows = [*answer.get("options", []), *answer.get("near", [])]
        blocks = [*item["stem"], *item["explanation"]]
        blocks += [block for option in answer.get("options", []) for block in option["content"]]
        said = [block["text"] for block in blocks if block["type"] == "paragraph"]
        return said + [row["feedback"] for row in rows]

    for skill in ("cy-5-4", "cy-5-6"):
        for item in ports.variants[skill]:
            for text in words(item):
                # An exponent, as in 2^1024, is part of the notation.
                assert not re.search(r"(?<![\d,^])\d{4,}", text), (item["id"], text)


def test_port_tags_name_real_objectives_and_assessed_codes(ports):
    skills = yaml.safe_load((ROOT / "specs/framework/skills.yaml").read_text(encoding="utf-8"))
    assessed = {row["id"] for row in skills["skills"] if row["assessed"]}
    objectives = {
        objective["id"]
        for path in (ROOT / "specs/framework").glob("unit-*.yaml")
        for topic in yaml.safe_load(path.read_text(encoding="utf-8"))["topics"]
        for objective in topic["learning_objectives"]
    }
    for found in ports.variants.values():
        for item in found:
            assert item["tags"]["code"] in assessed
            assert set(item["tags"]["lo"]) <= objectives


def test_typed_port_answers_name_two_or_three_mistakes(ports):
    for found in ports.variants.values():
        for item in found:
            if "near" in item["answer"]:
                assert 2 <= len(item["answer"]["near"]) <= 3, item["id"]


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict | list):
        for part in value.values() if isinstance(value, dict) else value:
            yield from strings(part)


def test_port_powers_written_as_plain_text_are_tidy(ports):
    # Cyber items write powers in prose, such as 2^28, where the engine's TeX rule does not look.
    found = 0
    for items in ports.variants.values():
        for item in items:
            for text in strings(item):
                for power in re.findall(r"\w+\^\w+", text):
                    found += 1
                    assert mathwrite.faults(power) == [], (item["id"], text)
    assert found


def wrong_keys(item: dict):
    """The same question with each other plausible thing marked as the key."""
    answer = item["answer"]
    if answer["kind"] == "choice":
        for index, option in enumerate(answer["options"]):
            if not option["correct"]:
                changed = copy.deepcopy(item)
                for i, row in enumerate(changed["answer"]["options"]):
                    row["correct"] = i == index
                yield changed
    else:
        for row in answer["near"]:
            changed = copy.deepcopy(item)
            changed["answer"]["accept"] = [row["value"]]
            changed["answer"]["near"] = []
            yield changed


def test_every_port_solver_refuses_a_wrong_key(ports):
    solvers = {}
    for path in engine.discover():
        loaded = engine.load(path)
        solvers.update({(loaded.SKILL, t.key): t.solve for t in loaded.TEMPLATES})
    checks = {
        "choice": engine._check_choice,
        "numeric": engine._check_numeric,
        "short": engine._check_short,
    }
    for skill, found in ports.variants.items():
        for item in found:
            solve = solvers[skill, item["id"].rsplit("-", 2)[1][:-1]]
            for changed in wrong_keys(item):
                with pytest.raises(engine._Wrong):
                    checks[changed["answer"]["kind"]](changed, solve)


def imported_modules(path: Path) -> set[str]:
    return {str(file.relative_to(engine.SOURCE_ROOT)) for file in engine.source_closure(path)}


def test_port_solvers_import_nothing_that_made_a_key():
    solvers = [path for path in SOLVERS.glob("*.py") if path.name != "__init__.py"]
    assert len(solvers) == 8
    drawing = {path for path in (engine.TEMPLATE_ROOT / "cy").glob("*.py")}
    drawing = {path.resolve() for path in drawing if path.name != "__init__.py"}
    for path in solvers:
        reached = engine.source_closure(path)
        assert not drawing & set(reached), path.name
        for file in imported_modules(path):
            assert not file.startswith(("apcy/drills", "apcy/verify")), (path.name, file)
        calls = {n.id for n in ast.walk(ast.parse(path.read_text())) if isinstance(n, ast.Name)}
        assert not calls & {"__import__", "importlib", "eval", "exec"}, path.name
    # The same walk does see a drill when there is one.
    assert "apcy/drills/files.py" in imported_modules(engine.TEMPLATE_ROOT / "cy/topic_5_2.py")


def test_port_solvers_load_no_key_maker_at_run_time():
    names = [f"apcy.trainer.templates.cy.solvers.{p.stem}" for p in SOLVERS.glob("topic_*.py")]
    code = (
        "import sys, importlib\n"
        f"[importlib.import_module(n) for n in {names!r}]\n"
        "print([m for m in sys.modules if m.startswith(('apcy.drills', 'apcy.verify'))])"
    )
    environment = {**os.environ, "PYTHONPATH": str(ROOT / "tools")}
    command = [sys.executable, "-c", code]
    out = subprocess.run(command, env=environment, capture_output=True, check=True, text=True)
    assert out.stdout.strip() == "[]"


def test_port_levels_ask_for_more(ports):
    def group(prefix: str) -> list[dict]:
        return [i for items in ports.variants.values() for i in items if i["id"].startswith(prefix)]

    for level in "mh":
        swaps = group(f"cy-3-4-t2{level}")
        unchanged = sum("still decides" in engine.plain_text(i["explanation"]) for i in swaps)
        assert 16 <= unchanged <= 48
    assert {len(i["stem"][2]["rows"]) for i in group("cy-3-4-t1h")} == {7, 8}
    precedence = [engine.plain_text(i["explanation"]) for i in group("cy-5-2-t4h")]
    for mark in ("even though they are in", "whatever the other", "is not the owner but is in"):
        assert any(mark in text for text in precedence), mark


def _named_number(origin: str, level: str, text: str) -> int | None:
    """The number a learner could rank an option by."""
    pattern = {
        ("packet-trace", "easy"): r"Rule (\d+)",
        ("packet-trace", "medium"): r"Rule (\d+)",
        ("packet-trace", "hard"): r"Rule (\d+)",
        ("login-window", "medium"): r".* with (\d+) failure",
        ("keyspace", "hard"): r".* has ([\d,]+) times",
    }.get((origin, level))
    if pattern:
        return int(re.match(pattern, text)[1].replace(",", ""))
    return None


def test_no_port_key_is_found_by_its_size(ports):
    ranks = collections.defaultdict(collections.Counter)
    for item in (item for items in ports.variants.values() for item in items):
        origin, level = item["origin"]["from"], item["difficulty"]
        options = item["answer"].get("options", [])
        values = [_named_number(origin, level, engine.plain_text(o["content"])) for o in options]
        if not values or values[0] is None:
            continue
        assert len(set(values)) == 4, item["id"]  # a number offered twice would be a tell too
        key = next(value for value, option in zip(values, options) if option["correct"])
        ranks[origin, level][sorted(values).index(key)] += 1
        if origin == "login-window":  # nor may the sources say which one is meant
            named = collections.Counter(engine.plain_text(o["content"]).split()[0] for o in options)
            assert sorted(named.values()) == [2, 2], item["id"]
    assert len(ranks) == 5
    for where, found in ranks.items():
        assert set(found) == {0, 1, 2, 3} and max(found.values()) <= engine.COUNT * 2 // 5, (
            where,
            found,
        )


# -- the key's shape -----------------------------------------------------------------


def test_an_infinity_is_as_long_as_one_sign():
    options = [r"-\infty", r"\sqrt{2}", "-2"]
    assert distract.lengths([[engine.math(tex)] for tex in options]) == [2, 2, 2]


def test_a_longer_pool_takes_the_key_out_of_the_longest_place():
    key = "x" * 6
    pool = [(value, "Off.") for value in ("x", "xx", "xxx", "x" * 8, "x" * 9, "x" * 10)]

    def longest(rng) -> int:
        answer = distract.choices(key, pool, why="Yes.", show=str, rng=rng)
        texts = [option.content for option in answer.options]
        return max(texts, key=len) == key

    assert longest(None) == 1  # the first three are the short ones: the key always shows
    found = sum(longest(Random(n)) for n in range(200))
    assert 30 < found < 70  # of 200: about one in four


# -- what authors copy ---------------------------------------------------------------


def reached(function, root: Path, seen: set) -> set:
    """The template and helper functions a function refers to, directly or through others."""
    cells = (cell.cell_contents for cell in function.__closure__ or ())
    scope = {**function.__globals__, **dict(zip(function.__code__.co_freevars, cells))}

    def value_of(node):
        if isinstance(node, ast.Name):
            return scope.get(node.id)
        base = value_of(node.value) if isinstance(node, ast.Attribute) else None
        return getattr(base, node.attr, None) if inspect.ismodule(base) else None

    for node in ast.walk(ast.parse(textwrap.dedent(inspect.getsource(function)))):
        value = value_of(node)
        inside = value.values() if isinstance(value, dict) else value
        for found in inside if isinstance(value, (dict, list, tuple)) else [value]:
            if not inspect.isfunction(found) or found in seen:
                continue
            path = Path(found.__code__.co_filename)
            ours = path.is_relative_to(root) or path.is_relative_to(engine.SOURCE_ROOT / "apcy")
            if ours and path.parent != engine.SOURCE_ROOT / "apcy/trainer":
                seen.add(found)
                reached(found, root, seen)
    return seen


def shared_by_draw_and_solve(root: Path) -> list[str]:
    return [
        f"{path.stem}-{template.key}: {function.__qualname__}"
        for path in engine.discover(root)
        for template in engine.load(path).TEMPLATES
        for function in reached(template.draw, root, set()) & reached(template.solve, root, set())
    ]


@pytest.mark.parametrize("root", [engine.TEMPLATE_ROOT, SAMPLES], ids=["ports", "samples"])
def test_no_solver_shares_a_function_with_its_draw(root):
    assert engine.discover(root)
    assert shared_by_draw_and_solve(root) == []


def test_a_shared_helper_is_seen(tmp_path):
    shared = "def seven():\n    return 7\n\n\ndef draw(rng, level):\n    seven()"
    body = BASE.replace("def draw(rng, level):", shared)
    solve = "def again():\n    return seven()\n\n\ndef solve(q):\n    again()"
    body = body.replace("def solve(q):", solve)
    assert shared_by_draw_and_solve(module(tmp_path, body=body)) == ["seeded-t1: seven"]


def test_the_sample_templates_pass():
    built = engine.build(root=SAMPLES, cache=None, processes=4)
    assert built.failures == []
    assert {skill: len(items) for skill, items in built.variants.items()} == {
        "bc-u10-geometric": 2 * engine.COUNT,
        "bc-u6-accumulation-function": 2 * engine.COUNT,
        "sat-m-a-01": 2 * engine.COUNT,
    }
    for items in built.variants.values():
        assert {item["answer"]["kind"] for item in items} == {"choice"}


def test_the_example_in_the_module_docstring_passes(tmp_path):
    lines = engine.__doc__.split("A complete module::\n")[1].split("Rules for authors:")[0]
    example = textwrap.dedent(lines)
    assert failures(module(tmp_path, body=example)) == []


# -- timing, on request --------------------------------------------------------------

SYNTHETIC = """
from fractions import Fraction
from apcy.trainer import distract, mathread, mathwrite
from apcy.trainer.template import Draft, Numeric, Template, formulas, math

SKILL = "bc-u1-syn-{index}"


def draw(rng, level):
    a, b, at = rng.randint(2, 40), rng.randint(2, 40), rng.randint(2, 9)
    f = mathwrite.polynomial({{3: a, 1: b}})
    key = {key}
    return Draft([math("f(x) = " + f), math(f"x = {{at}}")], {answer}, "Work it out.")


def solve(q):
    definition, point = formulas(q.stem)
    _, _, f = mathread.read_function(definition)
    at = int(point.split("= ")[1])
    value = {solve}
    return Fraction(int(mathread.mpmath.nint(value))) if mathread.close(
        value, mathread.mpmath.nint(value)) else value


TEMPLATES = [Template("t1", 1, {levels}, draw, solve)]
"""
KINDS = (
    # derivative by finite differences, value by substitution, integral by quadrature
    ("3 * a * at**2 + b", "mathread.derivative(f, at)"),
    ("a * at**3 + b * at", "f(at)"),
    ("Fraction(a, 4) * at**4 + Fraction(b, 2) * at**2", "mathread.integral(f, 0, at)"),
    ("a * at**3 + b * at", "f(at)"),
)
CHOICE = (
    'distract.choices(key, [(key + 1, "Off."), (key - 1, "Off."), (2 * key, "Twice.")], why="Yes.")'
)


@pytest.mark.skipif("APCY_TRAINER_BENCH" not in os.environ, reason="timing run, on request")
def test_120_templates_in_time(tmp_path):
    (tmp_path / "bc").mkdir(parents=True)
    for index in range(120):
        key, solve = KINDS[index % len(KINDS)]
        source = SYNTHETIC.format(
            index=index,
            key=key,
            solve=solve,
            answer=CHOICE if index % 2 else "Numeric(key)",
            levels=("easy", "medium") if index < 60 else ("easy", "medium", "hard"),
        )
        (tmp_path / "bc" / f"syn_{index:03}.py").write_text(source, encoding="utf-8")
    cache = tmp_path / "cache"
    for label, limit in (("cold", 90), ("cached", 10)):
        load = os.getloadavg()
        start = time.perf_counter()
        built = engine.build(root=tmp_path, processes=8, cache=cache)
        took = time.perf_counter() - start
        total = sum(map(len, built.variants.values()))
        print(json.dumps({"run": label, "seconds": round(took, 1), "items": total, "load": load}))
        assert built.failures == [] and total == 120 * engine.COUNT * 5 // 2
        assert took <= limit, f"{label}: {took:.1f}s over {limit}s at load {load}"


def test_a_printed_decimal_is_exact():
    """A value with more than six significant digits is printed in full."""
    from fractions import Fraction

    from apcy.trainer.templates.bc._shared import decimal

    cases = {
        Fraction(1234567, 2): "617283.5",
        Fraction(-4000001, 8): "-500000.125",
        Fraction(1, 2**10): "0.0009765625",
        Fraction(-3, 4): "-0.75",
        Fraction(12345678): "12345678",
    }
    for value, printed in cases.items():
        assert decimal(value) == printed
        assert Fraction(decimal(value)) == value
    with pytest.raises(engine.Reject):
        decimal(Fraction(1, 3))
