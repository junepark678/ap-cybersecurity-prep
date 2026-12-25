"""Run repository gates registered one command per line.

Gates run concurrently. A line reading ``wait`` lets every gate above it finish before any gate
below it starts, for a gate that writes what an earlier one reads. Each gate's output is printed
whole and in file order, and a table of their times follows. Every gate runs even after one fails,
and the exit status is that of the first failing gate in file order.
"""

import shlex
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


def _run(command: str) -> tuple[subprocess.CompletedProcess[bytes], float]:
    started = time.monotonic()
    result = subprocess.run(
        shlex.split(command), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False
    )
    return result, time.monotonic() - started


def main() -> int:
    groups: list[list[str]] = [[]]
    for line in Path("registry/gates.txt").read_text(encoding="utf-8").splitlines():
        command = line.strip()
        if command == "wait":
            groups.append([])
        elif command and not command.startswith("#"):
            groups[-1].append(command)
    status = 0
    table = []
    with ThreadPoolExecutor() as pool:
        for group in groups:
            for command, run in zip(group, [pool.submit(_run, command) for command in group]):
                result, seconds = run.result()
                print(f"+ {command}", flush=True)
                sys.stdout.buffer.write(result.stdout)
                sys.stdout.buffer.flush()
                status = status or result.returncode
                outcome = "failed" if result.returncode else "ok"
                table.append(f"{seconds:8.1f}  {outcome:6}  {command}")
    print("Gate seconds:", *table, sep="\n", flush=True)
    return status


if __name__ == "__main__":
    sys.exit(main())
