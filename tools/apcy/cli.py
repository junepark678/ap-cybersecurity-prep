"""Command line entry point."""

import argparse

from apcy import __version__
from apcy.framework import main as framework_main
from apcy.guard import main as guard_main
from apcy.study import main as study_main
from apcy.validate import main as validate_main
from apcy.verify import main as verify_main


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
    verify = subparsers.add_parser("verify", help="verify computable MCQ keys")
    verify.add_argument("path", help="exam directory or directory of exams")
    framework = subparsers.add_parser("framework", help="framework index checks")
    framework.add_argument("rest", nargs=argparse.REMAINDER)
    arguments = parser.parse_args()
    if arguments.command == "guard":
        raise SystemExit(guard_main())
    if arguments.command == "study":
        raise SystemExit(study_main(arguments.args))
    if arguments.command == "validate":
        raise SystemExit(validate_main(arguments.paths))
    if arguments.command == "verify":
        raise SystemExit(verify_main(arguments.path))
    if arguments.command == "framework":
        raise SystemExit(framework_main(arguments.rest))


if __name__ == "__main__":
    main()
