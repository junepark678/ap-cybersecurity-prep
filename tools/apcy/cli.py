"""Command line entry point."""

import argparse
from pathlib import Path

from apcy import __version__, drills, dupes, release_archive
from apcy.assemble import hash_main
from apcy.assemble import main as assemble_main
from apcy.bc_study import main as bc_study_main
from apcy.blueprint_cli import blueprint_main, keys_command
from apcy.content_lint import check_registry, lint_main
from apcy.council import main as council_main
from apcy.draft_gate import draft_gate
from apcy.framework import main as framework_main
from apcy.frq import gate_main as frq_gate_main
from apcy.frq import main as frq_main
from apcy.guard import main as guard_main
from apcy.pdf import default_output, render
from apcy.sat_study import main as sat_study_main
from apcy.study import main as study_main
from apcy.trainer.skills import check as trainer_skills_check
from apcy.trainer.skills import generate as trainer_skills_generate
from apcy.validate import main as validate_main
from apcy.verify import main as verify_main
from apcy.versioned import compile_plan_command


def main() -> None:
    parser = argparse.ArgumentParser(prog="apcy")
    parser.add_argument("--version", action="version", version=f"apcy {__version__}")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("guard", help="check clean-room repository rules")
    study = subparsers.add_parser("study", help="check guides and generate drills or the index")
    study.add_argument("args", nargs=argparse.REMAINDER)
    bc_study = subparsers.add_parser("study-bc", help="check and print Calculus BC study material")
    bc_study.add_argument("args", nargs=argparse.REMAINDER)
    sat_study = subparsers.add_parser("study-sat", help="check and print SAT study material")
    sat_study.add_argument("args", nargs=argparse.REMAINDER)
    drills.configure(subparsers.add_parser("drills", help="practice procedural skills"))
    compile_parser = subparsers.add_parser("compile", help="assemble derived exam artifacts")
    compile_parser.add_argument("exam_dir", type=Path)
    compile_parser.add_argument("-o", "--output", type=Path)
    compile_parser.add_argument("--check", action="store_true")
    plan_parser = subparsers.add_parser(
        "compile-plan", help="validate and compile a schema-v2 exam plan"
    )
    plan_parser.add_argument("plan_dir", type=Path)
    plan_parser.add_argument("-o", "--output", type=Path, required=True)
    pdf = subparsers.add_parser("render", help="typeset and check an exam or the study collection")
    pdf.add_argument("target", type=Path, metavar="EXAM_DIR|study")
    pdf.add_argument("-o", "--output", type=Path)
    pdf.add_argument("--paper", choices=["a4", "letter"], default="a4")
    pdf.add_argument("--check", action="store_true", help="only inspect existing output")
    release_archive.configure(
        subparsers.add_parser("release", help="build and verify release artifacts and records")
    )
    hash_parser = subparsers.add_parser("hash", help="print exam content hashes")
    hash_parser.add_argument("args", nargs=argparse.REMAINDER)
    validate = subparsers.add_parser(
        "validate", help="validate exam records, plans, topic drills, packages and samples"
    )
    validate.add_argument(
        "paths", nargs="+", help="exam, plan, sample or topic drill directory or file"
    )
    validate.add_argument(
        "--partial", action="store_true", help="check records in unfinished exam directories"
    )
    draft = subparsers.add_parser("draft", help="check production exams during drafting")
    draft.add_argument("action", choices=["gate"])
    framework = subparsers.add_parser("framework", help="framework index checks")
    framework.add_argument("rest", nargs=argparse.REMAINDER)
    trainer = subparsers.add_parser("trainer", help="Trainer content tools")
    trainer.add_argument("area", choices=["skills"])
    trainer.add_argument("action", choices=["check", "generate"])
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
    verify.add_argument("paths", nargs="+", help="exam directories or topic drill paths")
    verify.add_argument(
        "--partial", action="store_true", help="run hooks in unfinished exam directories"
    )
    blueprint = subparsers.add_parser("blueprint", help="blueprint rules and conformance")
    blueprint.add_argument("rest", nargs=argparse.REMAINDER)
    keys = subparsers.add_parser("keys", help="answer-key rules on drafted exams")
    keys.add_argument("rest", nargs=argparse.REMAINDER)
    frq = subparsers.add_parser("frq", help="free-response checks")
    frq_sub = frq.add_subparsers(dest="frq_command", required=True)
    frq_check = frq_sub.add_parser("check", help="check one FRQ record")
    frq_check.add_argument("path", type=Path)
    frq_gate = frq_sub.add_parser("gate", help="check every FRQ record under exams/")
    frq_gate.set_defaults(frq_gate=True)
    council = subparsers.add_parser("council", help="inspect review ledger status and bundles")
    council.add_argument("args", nargs=argparse.REMAINDER)
    arguments = parser.parse_args()
    if arguments.command == "guard":
        raise SystemExit(guard_main())
    if arguments.command == "study":
        raise SystemExit(study_main(arguments.args))
    if arguments.command == "study-bc":
        raise SystemExit(bc_study_main(arguments.args))
    if arguments.command == "study-sat":
        raise SystemExit(sat_study_main(arguments.args))
    if arguments.command == "drills":
        raise SystemExit(arguments.drill_main(arguments))
    if arguments.command == "render":
        output = arguments.output or default_output(arguments.target, arguments.paper)
        raise SystemExit(render(arguments.target, output, arguments.paper, arguments.check))
    if arguments.command == "release":
        raise SystemExit(release_archive.main(arguments))
    if arguments.command == "compile":
        compile_args = [str(arguments.exam_dir)]
        if arguments.output is not None:
            compile_args.extend(["-o", str(arguments.output)])
        if arguments.check:
            compile_args.append("--check")
        raise SystemExit(assemble_main(compile_args))
    if arguments.command == "compile-plan":
        raise SystemExit(compile_plan_command(arguments.plan_dir, arguments.output))
    if arguments.command == "hash":
        raise SystemExit(hash_main(arguments.args))
    if arguments.command == "validate":
        raise SystemExit(validate_main(arguments.paths, partial=arguments.partial))
    if arguments.command == "draft":
        raise SystemExit(draft_gate())
    if arguments.command == "blueprint":
        raise SystemExit(blueprint_main(arguments.rest))
    if arguments.command == "keys":
        raise SystemExit(keys_command(arguments.rest))
    if arguments.command == "verify":
        raise SystemExit(verify_main(arguments.paths, partial=arguments.partial))
    if arguments.command == "framework":
        raise SystemExit(framework_main(arguments.rest))
    if arguments.command == "trainer":
        if arguments.action == "generate":
            trainer_skills_generate()
        else:
            trainer_skills_check()
        print(f"Trainer skills {arguments.action} passed")
        return
    if arguments.command == "registry":
        raise SystemExit(check_registry())
    if arguments.command == "lint":
        raise SystemExit(lint_main(arguments.args))
    if arguments.command == "dupes":
        raise SystemExit(dupes.main(arguments))
    if arguments.command == "frq":
        if arguments.frq_command == "gate":
            raise SystemExit(frq_gate_main([]))
        raise SystemExit(frq_main([str(arguments.path)]))
    if arguments.command == "council":
        raise SystemExit(council_main(arguments.args))


if __name__ == "__main__":
    main()
