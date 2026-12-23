"""Helpers for importing completed SAT module solve evidence."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from apcy.sat_solves import SolveError, SolveModule, import_solves


def imported_module(form: str, module_id: str, *, reviews: Path, timed: Path) -> dict:
    """Return the verified solve projection for the current module and its two seals."""
    source = SolveModule.load(form, module_id, reviews=reviews.parent)
    source_dir = timed / module_id / source.source_sha256
    seal_paths = [source_dir / f"gpt-{model}" / "seal.json" for model in ("astra", "terra")]
    if not all(path.is_file() and not path.is_symlink() for path in seal_paths):
        raise SolveError(
            f"{source_dir}: current source must have exactly the astra and terra seals"
        )

    with tempfile.TemporaryDirectory(prefix="sat-multi-evidence-") as temporary:
        staged = []
        for original in seal_paths:
            target_dir = Path(temporary) / original.parent.name
            shutil.copytree(original.parent, target_dir)
            target = target_dir / "seal.json"
            staged.append(target)
        return import_solves(source, staged)
