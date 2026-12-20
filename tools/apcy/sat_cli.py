"""Command line of ``apcy blueprint sat check | generate | conform``.

Exit codes: 0 ok, 1 violations, 2 bad usage. ``check`` never writes. Diagnostics print one per line
in a deterministic order: rule group, then location.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from apcy import sat_blueprint as B
from apcy import sat_blueprint_constants as K
from apcy.blueprint import schema_violations
from apcy.rulelib import Violation
from apcy.sat_conform import SUBJECTS, conform, load_authored
from apcy.sat_evidence import (
    ABSENT,
    append_freeze,
    check_checks,
    check_evidence,
    check_screen,
    dump_evidence,
)
from apcy.yamlio import LoadError, load_yaml, load_yaml_text

USAGE = "usage: apcy blueprint sat {check|generate|freeze|conform} ..."


def _report(command: str, problems: list[Violation], ok_detail: str) -> int:
    for problem in B.sort_violations(problems):
        print(problem, file=sys.stderr)
    if problems:
        print(f"{command}: {len(problems)} problem(s)", file=sys.stderr)
        return 1
    print(f"{command}: ok{ok_detail}")
    return 0


def _parse(parser: argparse.ArgumentParser, argv: list[str]) -> argparse.Namespace | int:
    try:
        return parser.parse_args(argv)
    except SystemExit as stop:
        return stop.code if isinstance(stop.code, int) else 2


def _check_reviews(
    root: Path, forms: dict[str, dict], *, require_freeze: bool = False
) -> list[Violation]:
    """Check the evidence files found under `root`.

    An empty directory is not evidence. With `require_freeze` (the gate of the freeze PR) every
    form must have ``blueprint.yaml`` and ``checks.yaml`` and the batch must have ``screen.yaml``;
    a missing file is a violation whether or not its form passed the blueprint check.
    """
    found: list[Violation] = []
    if require_freeze:
        for number in range(1, K.FORMS + 1):
            for file in ("blueprint.yaml", "checks.yaml"):
                path = root / f"sat-{number}" / file
                if not path.is_file():
                    found.append(
                        Violation(
                            "evidence files",
                            f"sat-{number}/{path.stem}",
                            f"{file} absent",
                            f"{root.name}/sat-{number}/{file} for the freeze",
                        )
                    )
        if not (root / "batch" / "screen.yaml").is_file():
            found.append(
                Violation(
                    "evidence files",
                    "batch/screen",
                    "screen.yaml absent",
                    f"{root.name}/batch/screen.yaml for the freeze",
                )
            )
    for name, record in sorted(forms.items()):
        for file, check in (("blueprint.yaml", check_evidence), ("checks.yaml", check_checks)):
            path = root / name / file
            if path.is_file():
                try:
                    found += check(record, load_yaml(path), f"{root.name}/{name}/{path.stem}")
                except LoadError as error:
                    found.append(
                        Violation(
                            "load", f"{name}/{path.stem}", "unreadable", "strict YAML", str(error)
                        )
                    )
    screen = root / "batch" / "screen.yaml"
    if screen.is_file():
        try:
            found += check_screen(load_yaml(screen))
        except LoadError as error:
            found.append(Violation("load", "batch/screen", "unreadable", "strict YAML", str(error)))
    return found


def check_command(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy blueprint sat check")
    parser.add_argument(
        "--root", default=str(B.BLUEPRINT_DIR), help="directory of sat-1.yaml .. sat-5.yaml"
    )
    parser.add_argument(
        "--reviews", help="reviews/sat directory: also check the evidence files found there"
    )
    parser.add_argument(
        "--require-freeze",
        action="store_true",
        help="with --reviews: require all five forms' evidence and the batch screen",
    )
    parser.add_argument("--no-spec-pin", action="store_true", help="skip the specs/sat file test")
    arguments = _parse(parser, argv)
    if isinstance(arguments, int):
        return arguments
    if arguments.require_freeze and not arguments.reviews:
        print("apcy blueprint sat check: --require-freeze needs --reviews", file=sys.stderr)
        return 2
    root = Path(arguments.root)
    if not root.is_dir():
        print(f"apcy blueprint sat check: {root} is not a directory", file=sys.stderr)
        return 2
    reviews = Path(arguments.reviews) if arguments.reviews else None
    if reviews is not None and not reviews.is_dir():
        print(f"apcy blueprint sat check: {reviews} is not a directory", file=sys.stderr)
        return 2
    problems, read = B.check_root(root, spec_root=None if arguments.no_spec_pin else B.REPO)
    if reviews is not None:
        forms = {}
        for number in range(1, K.FORMS + 1):
            path = root / f"sat-{number}.yaml"
            if path.is_file():
                data, load_problems = B.load_form(path)
                if not load_problems:
                    forms[f"sat-{number}"] = data
        clean = {n: r for n, r in forms.items() if not B.check_form(r, stem=n, spec_root=None)}
        problems += _check_reviews(reviews, clean, require_freeze=arguments.require_freeze)
    return _report("apcy blueprint sat check", problems, f" ({read} form(s))")


def generate_command(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy blueprint sat generate")
    parser.add_argument("directory", help="where to write sat-1.yaml .. sat-5.yaml")
    arguments = _parse(parser, argv)
    if isinstance(arguments, int):
        return arguments
    directory = Path(arguments.directory)
    if directory.exists() and not directory.is_dir():
        print(f"apcy blueprint sat generate: {directory} is not a directory", file=sys.stderr)
        return 2
    written = B.write_forms(directory)
    print(f"apcy blueprint sat generate: wrote {len(written)} file(s) to {directory}")
    return 0


def _destination_problem(path: Path) -> str | None:
    """Why `path` cannot hold a freeze file, or None. Looks only; creates nothing."""
    if path.is_symlink():
        return "is a symbolic link"
    if path.exists():
        return None if path.is_file() else "exists and is not a file"
    for parent in path.parents:
        if parent.exists() or parent.is_symlink():
            return None if parent.is_dir() else f"{parent} is not a directory"
    return None


def _publish(texts: dict[Path, str]) -> str | None:
    """Write every file or none. Returns None, or the failure after restoring what was changed.

    Each text is staged beside its destination first and only then moved into place, so a failure
    to write leaves the destinations alone; a failure while moving restores the earlier files and
    removes the directories this call created.
    """
    backups: dict[Path, bytes | None] = {}
    staged: dict[Path, Path] = {}
    created: list[Path] = []
    moved: list[Path] = []
    try:
        for path in texts:
            backups[path] = path.read_bytes() if path.is_file() else None
            for parent in reversed(path.parents):
                if not parent.exists() and parent not in created:
                    created.append(parent)
            path.parent.mkdir(parents=True, exist_ok=True)
        for path, text in texts.items():
            temporary = path.with_name(path.name + ".freeze-tmp")
            temporary.write_text(text, encoding="utf-8")
            staged[path] = temporary
        for path, temporary in staged.items():
            os.replace(temporary, path)
            moved.append(path)
    except OSError as error:
        lost: list[str] = []
        for path in reversed(moved):
            try:
                if backups[path] is None:
                    path.unlink()
                else:
                    path.write_bytes(backups[path])
            except OSError:
                lost.append(str(path))
        for temporary in staged.values():
            temporary.unlink(missing_ok=True)
        for directory in reversed(created):
            try:
                directory.rmdir()
            except OSError:
                pass
        tail = f"could not restore {', '.join(lost)}" if lost else "every file restored"
        return f"cannot write: {error}; {tail}"
    return None


def _plan_freeze(
    root: Path, reviews: Path, date: str, reviewer_model: str, report: str
) -> tuple[dict[Path, str], list[str]]:
    """The complete text of every freeze file, or every reason it cannot be made. Writes nothing."""
    texts: dict[Path, str] = {}
    errors: list[str] = []
    for number in range(1, K.FORMS + 1):
        name = f"sat-{number}"
        record = load_yaml(root / f"{name}.yaml")
        path = reviews / name / "blueprint.yaml"
        blocked = _destination_problem(path)
        if blocked:
            errors.append(f"{name}: {path} {blocked}")
            continue
        try:
            existing = load_yaml(path) if path.is_file() else ABSENT
            evidence = append_freeze(
                record,
                existing,
                date=date,
                reviewer_model=reviewer_model,
                report=report,
            )
        except (LoadError, OSError, UnicodeError, ValueError) as error:
            errors.append(f"{name}: {error}")
            continue
        found = check_evidence(record, evidence, f"{reviews.name}/{name}/blueprint")
        if found:
            errors += [f"{name}: {problem}" for problem in B.sort_violations(found)]
            continue
        text = dump_evidence(evidence)
        try:
            reloaded = load_yaml_text(text)
        except LoadError as error:
            errors.append(f"{name}: the text to write does not load back: {error}")
            continue
        if reloaded != evidence:
            errors.append(f"{name}: the text to write differs from the validated record")
            continue
        texts[path] = text
    return texts, errors


def freeze_command(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy blueprint sat freeze")
    parser.add_argument("--root", default=str(B.BLUEPRINT_DIR), help="directory of the manifests")
    parser.add_argument("--reviews", required=True, help="reviews/sat directory to write into")
    parser.add_argument(
        "--date", required=True, help="YYYY-MM-DD of the round (never read from a clock)"
    )
    parser.add_argument(
        "--reviewer-model", required=True, help="who reviewed, as it should be recorded"
    )
    parser.add_argument("--report", required=True, help="repository-relative Markdown report path")
    arguments = _parse(parser, argv)
    if isinstance(arguments, int):
        return arguments
    root, reviews = Path(arguments.root), Path(arguments.reviews)
    if not root.is_dir():
        print(f"apcy blueprint sat freeze: {root} is not a directory", file=sys.stderr)
        return 2
    problems, _ = B.check_root(root, spec_root=B.REPO)
    if problems:
        for problem in B.sort_violations(problems):
            print(problem, file=sys.stderr)
        print("apcy blueprint sat freeze: the manifests do not pass check", file=sys.stderr)
        return 1
    texts, errors = _plan_freeze(
        root, reviews, arguments.date, arguments.reviewer_model, arguments.report
    )
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        print(
            f"apcy blueprint sat freeze: {len(errors)} problem(s); no file was written",
            file=sys.stderr,
        )
        return 1
    failure = _publish(texts)
    if failure:
        print(f"apcy blueprint sat freeze: {failure}", file=sys.stderr)
        return 1
    print(f"apcy blueprint sat freeze: wrote {len(texts)} file(s) to {reviews}")
    return 0


def conform_command(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy blueprint sat conform")
    parser.add_argument("items", nargs="+", help="authored item records (schema sat-authored)")
    parser.add_argument("--root", default=str(B.BLUEPRINT_DIR), help="directory of the blueprints")
    parser.add_argument("--complete", action="store_true", help="every item must be authored")
    parser.add_argument("--subject", choices=SUBJECTS, help="with --complete: one section only")
    arguments = _parse(parser, argv)
    if isinstance(arguments, int):
        return arguments
    if arguments.subject and not arguments.complete:
        print("apcy blueprint sat conform: --subject needs --complete", file=sys.stderr)
        return 2
    root = Path(arguments.root)
    if not root.is_dir():
        print(f"apcy blueprint sat conform: {root} is not a directory", file=sys.stderr)
        return 2
    problems: list[Violation] = []
    count = 0
    claimed: dict[str, str] = {}
    for name in arguments.items:
        path = Path(name)
        if not path.is_file():
            print(f"apcy blueprint sat conform: {path} is not a file", file=sys.stderr)
            return 2
        authored, errors = load_authored(path)
        problems += errors
        if errors:
            continue
        # A parsed null (empty file, `null`, only comments) is not a load failure: the schema
        # rejects it here, before any form can be looked up.
        shape = schema_violations(Path(path.name), "sat-authored", authored)
        if shape:
            problems += shape
            continue
        form = authored["form"]
        blueprint = root / f"{form}.yaml"
        if not isinstance(form, str) or not blueprint.is_file():
            problems.append(
                Violation("conform id", path.name, f"form {form!r}", f"a blueprint in {root}")
            )
            continue
        try:
            record = load_yaml(blueprint)
        except LoadError as error:
            problems.append(Violation("load", form, "unreadable", "strict YAML", str(error)))
            continue
        broken = B.check_form(record, stem=form, spec_root=B.REPO)
        if broken:
            problems += broken
            continue
        found, notices = conform(
            record,
            authored,
            complete=arguments.complete,
            subject=arguments.subject,
            label=path.name,
            claimed=claimed,
        )
        for notice in notices:
            print(f"notice: {notice}")
        problems += found
        count += 1
    return _report("apcy blueprint sat conform", problems, f" ({count} record(s))")


def sat_main(argv: list[str]) -> int:
    if not argv or argv[0] not in ("check", "generate", "freeze", "conform"):
        print(USAGE, file=sys.stderr)
        return 2
    handler = {
        "check": check_command,
        "generate": generate_command,
        "freeze": freeze_command,
        "conform": conform_command,
    }
    return handler[argv[0]](argv[1:])
