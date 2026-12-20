"""The writer behind ``apcy blueprint sat freeze``: one lock, directory handles, owned staging.

A freeze writes the five ``reviews/sat/sat-N/blueprint.yaml`` files as one batch: all five or none.
The design, in the order it runs:

1. **The review root is opened once, without following a link.** ``--reviews`` itself must not be a
   symbolic link (it is refused, not resolved; the directories *above* it are the caller's own
   path and are not examined). It is opened ``O_DIRECTORY | O_NOFOLLOW`` and every later step is
   relative to that handle (``dir_fd=``), so nothing can redirect a path component afterwards.
2. **One lock for the whole operation.** An exclusive, non-blocking ``flock`` on ``.freeze.lock``
   in the root (``O_CREAT | O_NOFOLLOW``) is held from the first read to the last cleanup and
   released in ``finally``. A second freeze does not wait: it fails at once with a diagnostic and
   writes nothing. The lock file is never deleted (removing it would let a waiter and a newcomer
   lock different inodes).
3. **Every form directory is opened by handle, without following a link,** before anything is read
   or staged. A symbolic link, a non-directory or an unreadable directory is refused. The root, the
   five directories and the existing destination files must have distinct
   ``(st_dev, st_ino)`` identities, which catches hard-linked or bind-mounted aliases that a link
   check cannot see.
4. **Snapshots.** Each destination is read once under the lock, through its directory handle. The
   plan is made from those bytes, and the same bytes are the rollback copy.
5. **Owned, exclusively created staging files** (``O_CREAT | O_EXCL | O_NOFOLLOW`` in the
   destination directory, with a random name), so a stale file or link of any name is never opened.
   The name is recorded as owned before anything is written, and only owned files are ever moved or
   deleted.
6. **Replacement and rollback.** Immediately before the first replacement every directory is
   looked up again by name and must still be the handle held (same identity, not a link), and every
   destination must still hold its snapshot. A failure while replacing restores the earlier files
   from the snapshots and removes only what this call created.
7. **Cleanup and the exception boundary.** Owned files are removed one by one; each failure is
   reported, never raised. Every filesystem error ends in a diagnostic and a non-zero exit, never a
   traceback.
"""

from __future__ import annotations

import contextlib
import errno
import fcntl
import os
import secrets
import stat
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from apcy import sat_blueprint as B
from apcy import sat_blueprint_constants as K
from apcy.sat_evidence import ABSENT, append_freeze, check_evidence, dump_evidence
from apcy.yamlio import LoadError, load_yaml, load_yaml_text

LOCK_NAME = ".freeze.lock"
FILE = "blueprint.yaml"
DIRECTORY = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
FORMS = [f"sat-{number}" for number in range(1, K.FORMS + 1)]


class FreezeError(Exception):
    """A freeze that must stop with this diagnostic (and, if it printed any, wrote nothing)."""


def identity(info: os.stat_result) -> tuple[int, int]:
    """What a file or directory *is*, whatever name reached it."""
    return (info.st_dev, info.st_ino)


@dataclass
class Snapshot:
    """What a destination held when the lock was taken: absent (`data` None) or these bytes."""

    data: bytes | None
    mode: int | None


@dataclass
class Plan:
    texts: dict[str, str] = field(default_factory=dict)
    prior: dict[str, Snapshot] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)


class Session:
    """The locked review root: its handle, the lock, and the form directories opened so far."""

    def __init__(self, reviews: Path, root: int) -> None:
        self.reviews = reviews
        self.root = root
        self.forms: dict[str, int] = {}

    def where(self, name: str) -> str:
        return str(self.reviews / name / FILE)

    def close(self) -> None:
        for descriptor in [*self.forms.values(), self.root]:
            with contextlib.suppress(OSError):
                os.close(descriptor)
        self.forms.clear()


@contextlib.contextmanager
def freeze_session(reviews: Path) -> Iterator[Session]:
    """Open `reviews` without following a link and hold its exclusive lock, or raise at once."""
    try:
        reviews.mkdir(parents=True, exist_ok=True)
        root = os.open(reviews, DIRECTORY)
    except OSError as error:
        raise FreezeError(
            f"cannot open the review directory {reviews}: {error.strerror} "
            "(a symbolic link in its place is refused)"
        ) from error
    session = Session(reviews, root)
    try:
        try:
            lock = os.open(
                LOCK_NAME,
                os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW | os.O_CLOEXEC,
                0o644,
                dir_fd=root,
            )
        except OSError as error:
            raise FreezeError(
                f"cannot open the lock {reviews / LOCK_NAME}: {error.strerror}"
            ) from error
        try:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as error:
                raise FreezeError(
                    f"another freeze holds {reviews / LOCK_NAME} ({error.strerror}); "
                    "wait for it to finish and run this one again; nothing was written"
                ) from error
            yield session
        finally:
            os.close(lock)  # closing the descriptor releases the lock
    finally:
        session.close()


def open_form(session: Session, name: str) -> int | None:
    """The handle of one form directory, opened without following a link; None if absent."""
    where = session.reviews / name
    try:
        descriptor = os.open(name, DIRECTORY, dir_fd=session.root)
    except FileNotFoundError:
        return None
    except OSError as error:
        if error.errno in (errno.ELOOP, errno.ENOTDIR):
            try:
                kind = os.stat(name, dir_fd=session.root, follow_symlinks=False).st_mode
            except OSError:
                kind = 0
            raise FreezeError(
                f"{where}: is a symbolic link"
                if stat.S_ISLNK(kind)
                else f"{where}: is not a directory"
            ) from error
        raise FreezeError(f"{where}: {error.strerror}") from error
    session.forms[name] = descriptor
    return descriptor


def stat_file(session: Session, name: str) -> os.stat_result | None:
    """The state of one destination file, without following a link; None if absent."""
    descriptor = session.forms.get(name)
    if descriptor is None:
        return None
    try:
        info = os.stat(FILE, dir_fd=descriptor, follow_symlinks=False)
    except FileNotFoundError:
        return None
    if stat.S_ISLNK(info.st_mode):
        raise FreezeError(f"{session.where(name)}: is a symbolic link")
    if not stat.S_ISREG(info.st_mode):
        raise FreezeError(f"{session.where(name)}: exists and is not a file")
    return info


def read_file(session: Session, name: str) -> bytes:
    descriptor = os.open(
        FILE, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC, dir_fd=session.forms[name]
    )
    try:
        chunks = []
        while chunk := os.read(descriptor, 1 << 20):
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        os.close(descriptor)


def _aliases(found: dict[tuple[int, int], list[str]], errors: list[str]) -> None:
    for names in found.values():
        if len(names) > 1:
            errors.append(f"{' and '.join(names)} are the same file or directory (device, inode)")


def plan_freeze(session: Session, root: Path, date: str, reviewer_model: str, report: str) -> Plan:
    """The complete text of every freeze file, or every reason it cannot be made. Writes nothing.

    Every form directory is opened, and the review root, the directories and the destination
    files are shown to be distinct things, before any file is read.
    """
    plan = Plan()
    seen: dict[tuple[int, int], list[str]] = {}
    try:
        seen.setdefault(identity(os.fstat(session.root)), []).append("the review directory")
    except OSError as error:
        plan.errors.append(f"the review directory: {error.strerror}")
    for name in FORMS:
        try:
            descriptor = open_form(session, name)
            if descriptor is not None:
                seen.setdefault(identity(os.fstat(descriptor)), []).append(name)
        except (FreezeError, OSError) as error:
            plan.errors.append(f"{name}: {error}")
    _aliases(seen, plan.errors)
    if plan.errors:
        return plan
    infos: dict[str, os.stat_result | None] = {}
    files: dict[tuple[int, int], list[str]] = {}
    for name in FORMS:
        try:
            infos[name] = stat_file(session, name)
        except (FreezeError, OSError) as error:
            plan.errors.append(f"{name}: {error}")
            continue
        if infos[name] is not None:
            files.setdefault(identity(infos[name]), []).append(session.where(name))
    _aliases(files, plan.errors)
    if plan.errors:
        return plan
    for name in FORMS:
        try:
            record = load_yaml(root / f"{name}.yaml")
            info = infos[name]
            data = None if info is None else read_file(session, name)
            snapshot = Snapshot(data, None if info is None else stat.S_IMODE(info.st_mode))
            existing = (
                ABSENT
                if data is None
                else load_yaml_text(data.decode("utf-8"), session.where(name))
            )
            evidence = append_freeze(
                record, existing, date=date, reviewer_model=reviewer_model, report=report
            )
            found = check_evidence(record, evidence, f"{session.reviews.name}/{name}/blueprint")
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
        plan.texts[name] = text
        plan.prior[name] = snapshot
    return plan


def _write_all(descriptor: int, data: bytes) -> None:
    view = memoryview(data)
    while view:
        view = view[os.write(descriptor, view) :]
    os.fsync(descriptor)


class _Staging:
    """Staging files created by this call, and the only files it may move or delete."""

    def __init__(self, session: Session) -> None:
        self.session = session
        self.owned: dict[tuple[int, str], str] = {}

    def stage(self, name: str, data: bytes, mode: int | None) -> tuple[int, str]:
        directory = self.session.forms[name]
        for _ in range(100):
            staged = f".{FILE}.freeze-{secrets.token_hex(6)}"
            try:
                descriptor = os.open(
                    staged,
                    os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | os.O_CLOEXEC,
                    0o600,
                    dir_fd=directory,
                )
            except FileExistsError:
                continue
            except OSError as error:
                raise FreezeError(f"{name}: cannot stage a file: {error.strerror}") from error
            break
        else:
            raise FreezeError(f"{name}: no unused staging name")
        key = (directory, staged)
        self.owned[key] = f"{name}/{staged}"  # owned before the first byte is written
        try:
            if mode is None:
                mask = os.umask(0)
                os.umask(mask)
                mode = 0o666 & ~mask
            os.fchmod(descriptor, mode)
            _write_all(descriptor, data)
        finally:
            os.close(descriptor)
        return key

    def release(self, key: tuple[int, str]) -> None:
        """The file was moved into place: it is no longer ours to delete."""
        self.owned.pop(key, None)

    def clean(self) -> list[str]:
        failed = []
        for (directory, staged), label in sorted(self.owned.items(), key=lambda e: e[1]):
            try:
                os.unlink(staged, dir_fd=directory)
            except FileNotFoundError:
                pass
            except OSError as error:
                failed.append(f"{label}: {error}")
        self.owned.clear()
        return failed


def _recheck(session: Session, plan: Plan) -> None:
    """Each directory is still the one held, and each destination still holds its snapshot."""
    for name in FORMS:
        held = session.forms.get(name)
        try:
            now = os.stat(name, dir_fd=session.root, follow_symlinks=False)
        except FileNotFoundError:
            now = None
        if held is None:
            if now is not None:
                raise FreezeError(
                    f"{session.reviews / name}: appeared while the freeze was running"
                )
            continue
        if now is None or stat.S_ISLNK(now.st_mode) or identity(now) != identity(os.fstat(held)):
            raise FreezeError(
                f"{session.reviews / name}: was replaced while the freeze was running"
            )
    for name, snapshot in plan.prior.items():
        info = stat_file(session, name)
        data = None if info is None else read_file(session, name)
        if data != snapshot.data:
            raise FreezeError(f"{session.where(name)}: changed while the freeze was running")


def publish(session: Session, plan: Plan) -> None:
    """Replace every destination with its text, or leave every file as it was.

    Raises ``FreezeError`` naming the failure, what was restored and anything that could not be.
    """
    staging = _Staging(session)
    created: list[str] = []
    replaced: list[str] = []
    try:
        for name in plan.texts:
            if name not in session.forms:
                os.mkdir(name, dir_fd=session.root)
                created.append(name)
                if open_form(session, name) is None:
                    raise FreezeError(f"{name}: disappeared after creation")
        staged = {
            name: staging.stage(name, text.encode("utf-8"), plan.prior[name].mode)
            for name, text in plan.texts.items()
        }
        _recheck(session, plan)
        for name, key in staged.items():
            directory = session.forms[name]
            os.replace(key[1], FILE, src_dir_fd=directory, dst_dir_fd=directory)
            staging.release(key)
            replaced.append(name)
    except (FreezeError, OSError) as error:
        problems = _restore(session, plan, replaced, staging)
        problems += [f"could not remove {entry}" for entry in staging.clean()]
        for name in reversed(created):
            # Created and opened are two facts: a directory whose open failed has no handle, and
            # is removed all the same. One failing step never skips the others.
            descriptor = session.forms.pop(name, None)
            if descriptor is not None:
                try:
                    os.close(descriptor)
                except OSError as inner:
                    problems.append(f"could not close the directory {name}: {inner}")
            try:
                os.rmdir(name, dir_fd=session.root)
            except FileNotFoundError:
                pass  # already gone: nothing left to clean
            except OSError as inner:
                problems.append(f"could not remove the directory {name}: {inner}")
        tail = "; ".join(problems) if problems else "every file restored"
        raise FreezeError(f"cannot write: {error}; {tail}") from error
    leftovers = staging.clean()
    if leftovers:
        raise FreezeError("written, but could not remove " + "; ".join(leftovers))


def _restore(session: Session, plan: Plan, replaced: list[str], staging: _Staging) -> list[str]:
    """Put back the destinations this call replaced, from the snapshots. Reports what failed."""
    failed = []
    for name in reversed(replaced):
        snapshot = plan.prior[name]
        directory = session.forms[name]
        try:
            if snapshot.data is None:
                os.unlink(FILE, dir_fd=directory)  # created by this call under the lock
            else:
                key = staging.stage(name, snapshot.data, snapshot.mode)
                os.replace(key[1], FILE, src_dir_fd=directory, dst_dir_fd=directory)
                staging.release(key)
        except OSError as error:
            failed.append(f"could not restore {session.where(name)}: {error}")
    return failed
