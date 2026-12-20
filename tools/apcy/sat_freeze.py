"""The writer behind ``apcy blueprint sat freeze``: one lock, owned staging files, snapshots.

A freeze writes the five ``reviews/sat/sat-N/blueprint.yaml`` files as one batch: all five or none.
The design, in the order it runs:

1. **One lock for the whole operation.** An exclusive, non-blocking ``flock`` on
   ``<reviews>/.freeze.lock`` (opened with ``O_CREAT | O_NOFOLLOW``) is held from the first read
   to the last cleanup and released in ``finally``. A second freeze does not wait: it fails at once
   with a diagnostic and writes nothing, so two runs can never interleave their replacements. The
   lock file is never deleted (removing it would let a waiter and a newcomer lock different inodes).
2. **Snapshots.** Under the lock every destination is inspected (``lstat``, so a symbolic link is
   refused) and its bytes are read once. The plan is made from those bytes, and the same bytes are
   the rollback copy.
3. **Owned, exclusively created staging files.** Each text is staged with ``tempfile.mkstemp`` in
   the destination's directory, so a stale file or symbolic link of any name is never opened or
   followed. The path is recorded as owned before anything is written to it, and only owned
   files are ever moved or deleted.
4. **Replacement and rollback.** Before the first replacement every destination is compared with
   its snapshot again. A failure while replacing restores the earlier files from the snapshots
   (through owned staging files) and removes only the destinations this call created.
5. **Cleanup and the exception boundary.** Owned files are removed one by one; each failure is
   reported, never raised. Every filesystem error, inspection of a parent directory included, ends
   in a diagnostic and a non-zero exit, never a traceback.
"""

from __future__ import annotations

import contextlib
import fcntl
import os
import stat
import tempfile
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from apcy import sat_blueprint as B
from apcy import sat_blueprint_constants as K
from apcy.sat_evidence import ABSENT, append_freeze, check_evidence, dump_evidence
from apcy.yamlio import LoadError, load_yaml, load_yaml_text

LOCK_NAME = ".freeze.lock"


class FreezeError(Exception):
    """A freeze that must stop with this diagnostic (and, if it printed any, wrote nothing)."""


@dataclass
class Snapshot:
    """What a destination held when the lock was taken: absent (`data` None) or these bytes."""

    data: bytes | None
    mode: int | None


@dataclass
class Plan:
    texts: dict[Path, str] = field(default_factory=dict)
    prior: dict[Path, Snapshot] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


@contextlib.contextmanager
def freeze_lock(reviews: Path) -> Iterator[None]:
    """Hold the exclusive lock of `reviews` or raise ``FreezeError`` at once."""
    try:
        reviews.mkdir(parents=True, exist_ok=True)
        descriptor = os.open(
            reviews / LOCK_NAME,
            os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC,
            0o644,
        )
    except OSError as error:
        raise FreezeError(f"cannot open the lock {reviews / LOCK_NAME}: {error}") from error
    try:
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as error:
            raise FreezeError(
                f"another freeze holds {reviews / LOCK_NAME} ({error.strerror}); "
                "wait for it to finish and run this one again; nothing was written"
            ) from error
        yield
    finally:
        os.close(descriptor)  # closing the descriptor releases the lock


def inspect(path: Path) -> Snapshot:
    """The state of one destination; ``FreezeError`` if a file cannot be replaced there."""
    try:
        info = path.lstat()
    except FileNotFoundError:
        return Snapshot(None, None)
    except NotADirectoryError as error:
        raise FreezeError(f"{path}: a parent is not a directory") from error
    if stat.S_ISLNK(info.st_mode):
        raise FreezeError(f"{path}: is a symbolic link")
    if not stat.S_ISREG(info.st_mode):
        raise FreezeError(f"{path}: exists and is not a file")
    return Snapshot(path.read_bytes(), stat.S_IMODE(info.st_mode))


def plan_freeze(root: Path, reviews: Path, date: str, reviewer_model: str, report: str) -> Plan:
    """The complete text of every freeze file, or every reason it cannot be made. Writes nothing."""
    plan = Plan()
    for number in range(1, K.FORMS + 1):
        name = f"sat-{number}"
        path = reviews / name / "blueprint.yaml"
        try:
            record = load_yaml(root / f"{name}.yaml")
            snapshot = inspect(path)
            existing = (
                ABSENT
                if snapshot.data is None
                else load_yaml_text(snapshot.data.decode("utf-8"), path)
            )
            evidence = append_freeze(
                record, existing, date=date, reviewer_model=reviewer_model, report=report
            )
            found = check_evidence(record, evidence, f"{reviews.name}/{name}/blueprint")
            if found:
                plan.errors += [f"{name}: {problem}" for problem in B.sort_violations(found)]
                continue
            text = dump_evidence(evidence)
            if load_yaml_text(text) != evidence:
                plan.errors.append(f"{name}: the text to write differs from the validated record")
                continue
        except (FreezeError, LoadError, OSError, UnicodeError, ValueError) as error:
            plan.errors.append(f"{name}: {error}")
            continue
        plan.texts[path] = text
        plan.prior[path] = snapshot
    return plan


def _write_all(descriptor: int, data: bytes) -> None:
    view = memoryview(data)
    while view:
        view = view[os.write(descriptor, view) :]
    os.fsync(descriptor)


class _Staging:
    """Staging files created by this call, and the only files it may move or delete."""

    def __init__(self) -> None:
        self.owned: set[Path] = set()

    def stage(self, destination: Path, data: bytes, mode: int | None) -> Path:
        descriptor, name = tempfile.mkstemp(
            dir=destination.parent, prefix=f".{destination.name}.freeze-"
        )
        path = Path(name)
        self.owned.add(path)  # owned before the first byte is written
        try:
            if mode is None:
                mask = os.umask(0)
                os.umask(mask)
                mode = 0o666 & ~mask
            os.fchmod(descriptor, mode)
            _write_all(descriptor, data)
        finally:
            os.close(descriptor)
        return path

    def release(self, path: Path) -> None:
        """The file was moved into place: it is no longer ours to delete."""
        self.owned.discard(path)

    def clean(self) -> list[str]:
        failed = []
        for path in sorted(self.owned):
            try:
                os.unlink(path)
            except FileNotFoundError:
                pass
            except OSError as error:
                failed.append(f"{path}: {error}")
        self.owned.clear()
        return failed


def publish(plan: Plan) -> None:
    """Replace every destination with its text, or leave every file as it was.

    Raises ``FreezeError`` naming the failure, what was restored and anything that could not be.
    """
    staging = _Staging()
    created: list[Path] = []
    replaced: list[Path] = []
    try:
        for path in plan.texts:
            if not path.parent.exists():
                path.parent.mkdir()
                created.append(path.parent)
        staged = {
            path: staging.stage(path, text.encode("utf-8"), plan.prior[path].mode)
            for path, text in plan.texts.items()
        }
        for path, snapshot in plan.prior.items():
            if inspect(path).data != snapshot.data:
                raise FreezeError(f"{path}: changed while the freeze was running")
        for path, temporary in staged.items():
            os.replace(temporary, path)
            staging.release(temporary)
            replaced.append(path)
    except (FreezeError, OSError) as error:
        problems = _restore(plan, replaced, staging)
        problems += [f"could not remove {entry}" for entry in staging.clean()]
        for directory in reversed(created):
            try:
                directory.rmdir()
            except OSError as inner:
                problems.append(f"could not remove the directory {directory}: {inner}")
        tail = "; ".join(problems) if problems else "every file restored"
        raise FreezeError(f"cannot write: {error}; {tail}") from error
    leftovers = staging.clean()
    if leftovers:
        raise FreezeError("written, but could not remove " + "; ".join(leftovers))


def _restore(plan: Plan, replaced: list[Path], staging: _Staging) -> list[str]:
    """Put back the destinations this call replaced, from the snapshots. Reports what failed."""
    failed = []
    for path in reversed(replaced):
        snapshot = plan.prior[path]
        try:
            if snapshot.data is None:
                os.unlink(path)  # created by this call under the lock
            else:
                backup = staging.stage(path, snapshot.data, snapshot.mode)
                os.replace(backup, path)
                staging.release(backup)
        except OSError as error:
            failed.append(f"could not restore {path}: {error}")
    return failed
