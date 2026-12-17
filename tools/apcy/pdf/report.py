"""Per-document results shared by the build log and the read-only checker."""

from __future__ import annotations

import json
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field
from xml.etree import ElementTree

from apcy.yamlio import LoadError

ERRORS = (OSError, ValueError, LoadError, ElementTree.ParseError, subprocess.CalledProcessError)


@dataclass
class Report:
    checks: list[dict] = field(default_factory=list)
    failures: int = 0

    def record(self, check: str, subject: str, error: Exception | None = None) -> None:
        row = {"check": check, "subject": subject, "ok": error is None}
        if error is not None:
            self.failures += 1
            row["error"] = str(error)
        self.checks.append(row)

    @contextmanager
    def check(self, name: str, subject: str) -> Iterator[None]:
        """Keep checking independent documents and properties after a defect."""
        try:
            yield
        except ERRORS as error:
            self.record(name, subject, error)
        else:
            self.record(name, subject)

    def json(self) -> str:
        return json.dumps({"failures": self.failures, "checks": self.checks}, indent=2) + "\n"

    def print(self) -> None:
        for row in self.checks:
            label = f"{row['check']} {row['subject']}"
            if row["ok"]:
                print(f"PASS {label}")
            else:
                print(f"FAIL {label}: {row['error']}", file=sys.stderr)
        print(f"render check: {self.failures} failure(s)")
