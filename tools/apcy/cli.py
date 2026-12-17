"""Command line entry point."""

import argparse
from pathlib import Path

from apcy import __version__
from apcy.assemble import hash_main
from apcy.assemble import main as assemble_main
from apcy.framework import main as framework_main
from apcy.guard import main as guard_main
from apcy.render.build import check_main as render_check_main
from apcy.render.build import main as render_main
from apcy.study import main as study_main
from apcy.validate import main as validate_main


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
    hash_parser = subparsers.add_parser("hash", help="print exam content hashes")
    hash_parser.add_argument("args", nargs=argparse.REMAINDER)
    validate = subparsers.add_parser(
        "validate", help="validate exam records, packages and samples against the schemas"
    )
    validate.add_argument("paths", nargs="+", help="exam directory, directory of exams, or file")
    framework = subparsers.add_parser("framework", help="framework index checks")
    framework.add_argument("rest", nargs=argparse.REMAINDER)
    render = subparsers.add_parser("render", help="render print booklets (PDF) and check them")
    render.add_argument("args", nargs=argparse.REMAINDER)
    render_check = subparsers.add_parser(
        "render-check", help="re-run the read-only render checks on a PDF directory"
    )
    render_check.add_argument("args", nargs=argparse.REMAINDER)
    arguments = parser.parse_args()
    if arguments.command == "guard":
        raise SystemExit(guard_main())
    if arguments.command == "study":
        raise SystemExit(study_main(arguments.args))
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
    if arguments.command == "framework":
        raise SystemExit(framework_main(arguments.rest))
    if arguments.command == "render":
        raise SystemExit(render_main(arguments.args))
    if arguments.command == "render-check":
        raise SystemExit(render_check_main(arguments.args))


if __name__ == "__main__":
    main()
