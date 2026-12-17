"""Run repository gates registered one command per line."""

import shlex
import subprocess
import sys
from pathlib import Path


def main() -> int:
    gate_file = Path("registry/gates.txt")
    commands = [
        line.strip()
        for line in gate_file.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    for command in commands:
        print(f"+ {command}", flush=True)
        result = subprocess.run(shlex.split(command), check=False)
        if result.returncode:
            return result.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
