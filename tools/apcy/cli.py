"""Command line entry point."""

import argparse

from apcy import __version__
from apcy.guard import main as guard_main


def main() -> None:
    parser = argparse.ArgumentParser(prog="apcy")
    parser.add_argument("--version", action="version", version=f"apcy {__version__}")
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser("guard", help="check clean-room repository rules")
    arguments = parser.parse_args()
    if arguments.command == "guard":
        raise SystemExit(guard_main())
