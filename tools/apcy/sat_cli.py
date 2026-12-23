"""Command line of ``apcy blueprint sat check | generate | conform``.

Exit codes: 0 ok, 1 violations, 2 bad usage. ``check`` never writes. Diagnostics print one per line
in a deterministic order: rule group, then location.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from apcy import sat_blueprint as B
from apcy import sat_blueprint_constants as K
from apcy.blueprint import schema_violations
from apcy.rulelib import Violation
from apcy.sat_conform import SUBJECTS, conform, load_authored
from apcy.sat_evidence import check_checks, check_evidence, check_screen, metadata_violations
from apcy.sat_freeze import FreezeError, freeze_session, plan_freeze, publish
from apcy.yamlio import LoadError, load_screen_yaml, load_yaml

SOLVE_ACTIONS = ("packet", "seal", "compare", "import-solves")
USAGE = (
    "usage: apcy blueprint sat "
    "{check|generate|freeze|conform|items|packet|seal|compare|import-solves} ..."
)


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
            found += check_screen(load_screen_yaml(screen))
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
    metadata = metadata_violations(
        {
            "date": arguments.date,
            "reviewer_model": arguments.reviewer_model,
            "report": arguments.report,
        },
        "arguments",
    )
    problems, _ = B.check_root(root, spec_root=B.REPO)
    if problems or metadata:
        for problem in B.sort_violations(problems) + metadata:
            print(problem, file=sys.stderr)
        what = "the manifests do not pass check" if problems else "the metadata is not valid"
        print(f"apcy blueprint sat freeze: {what}; no file was written", file=sys.stderr)
        return 1
    try:
        with freeze_session(reviews) as session:
            plan = plan_freeze(
                session, root, arguments.date, arguments.reviewer_model, arguments.report
            )
            if plan.errors:
                for error in plan.errors:
                    print(error, file=sys.stderr)
                print(
                    f"apcy blueprint sat freeze: {len(plan.errors)} problem(s); "
                    "no file was written",
                    file=sys.stderr,
                )
                return 1
            publish(session, plan)
    except (FreezeError, OSError) as error:
        print(f"apcy blueprint sat freeze: {error}", file=sys.stderr)
        return 1
    print(f"apcy blueprint sat freeze: wrote {len(plan.texts)} file(s) to {reviews}")
    return 0


def conform_command(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy blueprint sat conform")
    parser.add_argument("items", nargs="*", help="authored item records (schema sat-authored)")
    parser.add_argument("--root", default=str(B.BLUEPRINT_DIR), help="directory of the blueprints")
    parser.add_argument("--complete", action="store_true", help="every item must be authored")
    parser.add_argument("--subject", choices=SUBJECTS, help="with --complete: one section only")
    parser.add_argument("--package", type=Path, help="directory of one complete compiled v2 form")
    parser.add_argument("--items-root", type=Path, help="with --package: item root (items/sat)")
    parser.add_argument("--reviews", type=Path, help="with --package: freeze root (reviews/sat)")
    arguments = _parse(parser, argv)
    if isinstance(arguments, int):
        return arguments
    root = Path(arguments.root)
    if not root.is_dir():
        print(f"apcy blueprint sat conform: {root} is not a directory", file=sys.stderr)
        return 2
    if arguments.package is not None:
        if arguments.items or arguments.complete or arguments.subject:
            print(
                "apcy blueprint sat conform: --package is a separate, complete-form input",
                file=sys.stderr,
            )
            return 2
        from apcy.sat_items import ITEMS_DIR
        from apcy.sat_package_conform import conform_package

        found, proofs = conform_package(
            arguments.package,
            root,
            arguments.reviews or B.REPO / K.REVIEWS_SUBDIR,
            arguments.items_root or B.REPO / ITEMS_DIR,
        )
        for proof in proofs:
            print(proof)
        return _report("apcy blueprint sat conform", found, " (complete package)")
    if not arguments.items or arguments.items_root or arguments.reviews:
        print(
            "apcy blueprint sat conform: give authored records or --package DIR "
            "(--items-root and --reviews need --package)",
            file=sys.stderr,
        )
        return 2
    if arguments.subject and not arguments.complete:
        print("apcy blueprint sat conform: --subject needs --complete", file=sys.stderr)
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


def solves_command(action: str, argv: list[str]) -> int:
    from apcy import sat_items, sat_solves

    command = f"apcy blueprint sat {action}"
    parser = argparse.ArgumentParser(prog=command)
    parser.add_argument("form")
    parser.add_argument("module", help="one complete blueprint module")
    parser.add_argument("--root", type=Path, default=B.BLUEPRINT_DIR, help="blueprint directory")
    parser.add_argument("--items", type=Path, default=sat_items.ITEMS_DIR, help="item directory")
    parser.add_argument(
        "--reviews", type=Path, default=Path("reviews/sat"), help="draft ledger directory"
    )
    if action in ("packet", "seal"):
        parser.add_argument("--model", required=True, help="assigned, registered solver model id")
    if action == "seal":
        parser.add_argument("--answers", type=Path, required=True, help="signed answer YAML")
        parser.add_argument("--store", type=Path, required=True, help="external seal directory")
    else:
        parser.add_argument("-o", "--output", type=Path, required=True, help="new external path")
    if action in ("compare", "import-solves"):
        parser.add_argument(
            "--seals", nargs=2, type=Path, required=True, help="two seal.json paths"
        )
    args = _parse(parser, argv)
    if isinstance(args, int):
        return args
    try:
        source = sat_solves.SolveModule.load(
            args.form, args.module, blueprints=args.root, items=args.items, reviews=args.reviews
        )
        if action == "packet":
            path = sat_solves.packet(source, args.model, args.output)
        elif action == "seal":
            path = sat_solves.seal(source, args.model, args.answers, args.store)
        else:
            build = sat_solves.compare if action == "compare" else sat_solves.import_solves
            path = sat_solves.write_result(source, args.output, build(source, args.seals))
    except (OSError, UnicodeError, LoadError, sat_solves.SolveError) as error:
        print(f"{command}: {error}", file=sys.stderr)
        return 1
    print(path)
    return 0


def sat_main(argv: list[str]) -> int:
    if not argv or argv[0] not in (
        "check",
        "generate",
        "freeze",
        "conform",
        "items",
        *SOLVE_ACTIONS,
    ):
        print(USAGE, file=sys.stderr)
        return 2
    if argv[0] in SOLVE_ACTIONS:
        return solves_command(argv[0], argv[1:])
    if argv[0] == "items":
        from apcy.sat_items_cli import items_main

        return items_main(argv[1:])
    handler = {
        "check": check_command,
        "generate": generate_command,
        "freeze": freeze_command,
        "conform": conform_command,
    }
    return handler[argv[0]](argv[1:])
