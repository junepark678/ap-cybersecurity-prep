"""Command line entry point."""

import argparse

from apcy import __version__, dupes
from apcy.framework import main as framework_main
from apcy.guard import main as guard_main
from apcy.study import main as study_main
from apcy.validate import main as validate_main


def main() -> None:
    parser = argparse.ArgumentParser(prog="apcy")
    parser.add_argument("--version", action="version", version=f"apcy {__version__}")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("guard", help="check clean-room repository rules")
    study = subparsers.add_parser("study", help="lint and inspect study guides")
    study.add_argument("args", nargs=argparse.REMAINDER)
    validate = subparsers.add_parser(
        "validate", help="validate exam records, packages and samples against the schemas"
    )
    validate.add_argument("paths", nargs="+", help="exam directory, directory of exams, or file")
    framework = subparsers.add_parser("framework", help="framework index checks")
    framework.add_argument("rest", nargs=argparse.REMAINDER)
    dupes.configure(subparsers.add_parser("dupes", help="check bank duplicates and answer leaks"))
    arguments = parser.parse_args()
    if arguments.command == "guard":
        raise SystemExit(guard_main())
    if arguments.command == "study":
        raise SystemExit(study_main(arguments.args))
    if arguments.command == "validate":
        raise SystemExit(validate_main(arguments.paths))
    if arguments.command == "framework":
        raise SystemExit(framework_main(arguments.rest))
    if arguments.command == "dupes":
        raise SystemExit(dupes.main(arguments))


if __name__ == "__main__":
    main()
