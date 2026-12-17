"""Command line entry point."""

import argparse
from pathlib import Path

from apcy import __version__, dupes
from apcy.assemble import hash_main
from apcy.assemble import main as assemble_main
from apcy.blueprint_cli import blueprint_main, keys_command
from apcy.content_lint import check_registry, lint_main
from apcy.council import main as council_main
from apcy.framework import main as framework_main
from apcy.guard import main as guard_main
from apcy.pdf import render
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
    compile_parser = subparsers.add_parser("compile", help="assemble derived exam artifacts")
    compile_parser.add_argument("exam_dir", type=Path)
    compile_parser.add_argument("-o", "--output", type=Path)
    compile_parser.add_argument("--check", action="store_true")
    pdf = subparsers.add_parser("render", help="typeset and check printable exam documents")
    pdf.add_argument("exam_dir", type=Path)
    pdf.add_argument("-o", "--output", type=Path)
    pdf.add_argument("--paper", choices=["a4", "letter"], default="a4")
    pdf.add_argument("--check", action="store_true", help="only inspect existing output")
    hash_parser = subparsers.add_parser("hash", help="print exam content hashes")
    hash_parser.add_argument("args", nargs=argparse.REMAINDER)
    validate = subparsers.add_parser(
        "validate", help="validate exam records, packages and samples against the schemas"
    )
    validate.add_argument("paths", nargs="+", help="exam directory, directory of exams, or file")
    framework = subparsers.add_parser("framework", help="framework index checks")
    framework.add_argument("rest", nargs=argparse.REMAINDER)
    registry = subparsers.add_parser("registry", help="check fictional scenario registry")
    registry.add_argument("action", choices=["check"])
    lint = subparsers.add_parser("lint", help="lint content safety and style")
    lint.add_argument("args", nargs=argparse.REMAINDER)
    dupes.configure(
        subparsers.add_parser("dupes", help="near-duplicate and fingerprint collisions")
    )
    verify = subparsers.add_parser(
        "verify", help="prove computable answer keys with verification hooks"
    )
    verify.add_argument("paths", nargs="+", help="exam directory or directory of exams")
    blueprint = subparsers.add_parser("blueprint", help="blueprint rules and conformance")
    blueprint.add_argument("rest", nargs=argparse.REMAINDER)
    keys = subparsers.add_parser("keys", help="answer-key rules on drafted exams")
    keys.add_argument("rest", nargs=argparse.REMAINDER)
    council = subparsers.add_parser("council", help="inspect review ledger status and bundles")
    council.add_argument("args", nargs=argparse.REMAINDER)
    arguments = parser.parse_args()
    if arguments.command == "guard":
        raise SystemExit(guard_main())
    if arguments.command == "study":
        raise SystemExit(study_main(arguments.args))
    if arguments.command == "render":
        directory = "pdf" if arguments.paper == "a4" else "pdf-letter"
        output = arguments.output or Path("build") / arguments.exam_dir.name / directory
        raise SystemExit(render(arguments.exam_dir, output, arguments.paper, arguments.check))
    if arguments.command == "compile":
        compile_args = [str(arguments.exam_dir)]
        if arguments.output is not None:
            compile_args.extend(["-o", str(arguments.output)])
        if arguments.check:
            compile_args.append("--check")
        raise SystemExit(assemble_main(compile_args))
    if arguments.command == "hash":
        raise SystemExit(hash_main(arguments.args))
    if arguments.command == "validate":
        raise SystemExit(validate_main(arguments.paths))
    if arguments.command == "blueprint":
        raise SystemExit(blueprint_main(arguments.rest))
    if arguments.command == "keys":
        raise SystemExit(keys_command(arguments.rest))
    if arguments.command == "verify":
        raise SystemExit(verify_main(arguments.paths))
    if arguments.command == "framework":
        raise SystemExit(framework_main(arguments.rest))
    if arguments.command == "registry":
        raise SystemExit(check_registry())
    if arguments.command == "lint":
        raise SystemExit(lint_main(arguments.args))
    if arguments.command == "dupes":
        raise SystemExit(dupes.main(arguments))
    if arguments.command == "council":
        raise SystemExit(council_main(arguments.args))


if __name__ == "__main__":
    main()
