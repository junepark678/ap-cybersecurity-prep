"""`apcy trainer`: check, lock, solve, measure and compile Trainer content.

Adding a command: write a module with

    def configure(commands):
        parser = commands.add_parser("templates", help="...")
        parser.set_defaults(run=my_function)  # my_function(arguments) -> exit status

and name the module in `EXTENSIONS` below. Commands run from the repository root.
"""

from __future__ import annotations

import argparse
import sys
from importlib import import_module
from pathlib import Path

from apcy.trainer import brief, check, coverage, pack, review, skills
from apcy.trainer.compile import compile_packs
from apcy.trainer.load import Report, Skill, load
from apcy.trainer.lock import write_lock

EXTENSIONS: tuple[str, ...] = ()  # module names, such as "apcy.trainer.template_cli"


def _finish(report: Report, success: str) -> int:
    for warning in report.warnings:
        print(f"note: {warning}")
    for problem in report.problems:
        print(problem, file=sys.stderr)
    if report.problems:
        print(f"{len(report.problems)} problems", file=sys.stderr)
        return 1
    print(success)
    return 0


def _skills(arguments: argparse.Namespace) -> int:
    (skills.generate if arguments.action == "generate" else skills.check)()
    print(f"Trainer skills {arguments.action} passed")
    return 0


def _check(arguments: argparse.Namespace) -> int:
    _, report = check.check(Path("."), arguments.paths)
    return _finish(report, "Trainer content passed")


def _compile(arguments: argparse.Namespace) -> int:
    report = compile_packs(Path("."), arguments.output, arguments.source, arguments.programs)
    return _finish(report, f"Trainer packs written to {arguments.output}")


def _well_formed(skill: Skill, report: Report, refused: str) -> bool:
    """Whether items.yaml matches its schema; a command that reads inside items needs that."""
    schema = check.schema_problems("trainer-item", skill.document) if skill.document else []
    if schema:
        report.add(
            f"{skill.path}/items.yaml",
            f"{refused}: fix the {len(schema)} schema problems `apcy trainer check` lists",
        )
    return not schema


def _lock(arguments: argparse.Namespace) -> int:
    bank, report = load(Path("."), targets=arguments.paths)
    for skill in check.select(bank, arguments.paths, report):
        if not _well_formed(skill, report, "not locked"):
            continue
        if skill.broken:  # a lock without the failed template would drop it
            report.add(skill.path, "not locked: fix the failing templates first")
            continue
        written = write_lock(bank, skill)
        report.problems += written.problems
        report.warnings += [note for note in written.warnings if note not in report.warnings]
    return _finish(report, "Trainer locks written")


def _coverage(arguments: argparse.Namespace) -> int:
    bank, report = load(Path("."), targets=arguments.paths)
    skills = check.select(bank, arguments.paths, report)
    lines, short = coverage.report(bank, skills)
    print("\n".join(lines))
    if arguments.require_full and short:
        report.problems.append(f"{short} skills are below their targets")
    if arguments.require_release:
        report.problems += [
            f"{skill.id}: a release still needs {lacks}"
            for skill in skills
            if (lacks := coverage.release_gaps(skill))
        ]
    for problem in report.problems:
        print(problem, file=sys.stderr)
    return int(bool(report.problems))


def _solve_sheet(arguments: argparse.Namespace) -> int:
    bank, report = load(Path("."), arguments.source, targets=[arguments.skill])
    skill = bank.skills.get(arguments.skill)
    if skill is None:
        report.problems.append(f"unknown skill {arguments.skill}")
    else:
        _well_formed(skill, report, "no solve sheet")
    if report.problems:
        return _finish(report, "")
    text = review.solve_sheet(skill)
    if arguments.output:
        arguments.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


def _pack(arguments: argparse.Namespace) -> int:
    return pack.run(Path("."), arguments.directory, arguments.output)


def _brief(arguments: argparse.Namespace) -> int:
    return brief.run(Path("."), arguments.folder, arguments.output)


def _record_solve(arguments: argparse.Namespace) -> int:
    bank, report = load(Path("."), arguments.source)
    if not report.problems:
        report = review.record_solve(bank, arguments.answers)
    return _finish(report, "Solves recorded")


def configure(parser: argparse.ArgumentParser) -> None:
    """Add the Trainer's commands; each sets `run`, a function of the parsed arguments."""
    commands = parser.add_subparsers(dest="trainer_command", required=True)
    paths = {"nargs": "*", "metavar": "SKILL|DIR", "help": "default: every skill"}

    sub = commands.add_parser("skills", help="check or generate trainer/skills.json")
    sub.add_argument("action", choices=["check", "generate"])
    sub.set_defaults(run=_skills)
    sub = commands.add_parser("check", help="list every problem in the content")
    sub.add_argument("paths", **paths)
    sub.set_defaults(run=_check)
    sub = commands.add_parser("compile", help="check, then write the packs the app loads")
    sub.add_argument("-o", "--output", type=Path, required=True)
    sub.add_argument("--source", type=Path, help="another content tree (a fixture); schemas only")
    sub.add_argument(
        "--program",
        action="append",
        default=[],
        dest="programs",
        choices=["cy", "bc", "sat-rw", "sat-math"],
        help="only this program; repeatable (default: all)",
    )
    sub.set_defaults(run=_compile)
    sub = commands.add_parser("lock", help="pin the revisions of a skill in lock.json")
    sub.add_argument("paths", nargs="+", metavar="SKILL|DIR")
    sub.set_defaults(run=_lock)
    sub = commands.add_parser("coverage", help="content per skill against the targets")
    sub.add_argument("paths", **paths)
    sub.add_argument("--require-full", action="store_true", help="fail on any gap")
    sub.add_argument(
        "--require-release", action="store_true", help="fail on a skill too thin for a release"
    )
    sub.set_defaults(run=_coverage)
    sub = commands.add_parser("solve-sheet", help="unsolved items without keys, for a blind solver")
    sub.add_argument("skill", metavar="SKILL")
    sub.add_argument("-o", "--output", type=Path)
    sub.add_argument("--source", type=Path, help="the directory of a pack, in place of the bank")
    sub.set_defaults(run=_solve_sheet)
    sub = commands.add_parser("record-solve", help="add a solver's answers to review.yaml")
    sub.add_argument("answers", type=Path)
    sub.add_argument("--source", type=Path, help="the directory of a pack, in place of the bank")
    sub.set_defaults(run=_record_solve)
    sub = commands.add_parser("pack", help="gate new questions and write them as a dropped pack")
    sub.add_argument("directory", type=Path, metavar="DIR", help="holds content/<program>/<skill>/")
    sub.add_argument("-o", "--output", type=Path, required=True, metavar="FILE")
    sub.set_defaults(run=_pack)
    sub = commands.add_parser("brief", help="what to write next, from the sync folder's reports")
    sub.add_argument("folder", type=Path, metavar="FOLDER")
    sub.add_argument("-o", "--output", type=Path, required=True, metavar="FILE")
    sub.set_defaults(run=_brief)
    for name in EXTENSIONS:
        import_module(name).configure(commands)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy trainer", description="Trainer content tools")
    configure(parser)
    arguments = parser.parse_args(argv)
    return arguments.run(arguments)
