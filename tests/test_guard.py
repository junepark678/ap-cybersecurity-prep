from pathlib import Path

import pytest
from apcy.guard import violations


@pytest.mark.parametrize(
    ("relative_path", "content", "expected"),
    [
        ("reference.pdf", b"", "PDF file"),
        ("outside/image.png", b"png", "raster image"),
        ("scratchpad/notes.md", b"notes", "forbidden path segment"),
        ("app/index.html", b"College Board", "prohibited app mark"),
        ("app/index.html", b"Bluebook", "prohibited app mark"),
        ("app/index.html", b"Advanced Placement", "prohibited app mark"),
        ("app/index.html", "AP®".encode(), "prohibited app mark"),
    ],
)
def test_guard_rejects_seeded_cases(
    tmp_path: Path, relative_path: str, content: bytes, expected: str
) -> None:
    target = tmp_path / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)

    assert any(expected in item for item in violations(tmp_path))


@pytest.mark.parametrize("relative_path", ["app/src/assets/own/art.png", "study/assets/art.png"])
def test_guard_allows_owned_assets(tmp_path: Path, relative_path: str) -> None:
    target = tmp_path / relative_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"png")

    assert violations(tmp_path) == []


def test_protocol_constraints_match_canonical_copy() -> None:
    protocol = Path("docs/clean-room/protocol.md").read_bytes()
    canonical = Path("docs/clean-room/constraints.txt").read_bytes()
    start = protocol.index(b"```text\n") + len(b"```text\n")
    end = protocol.index(b"\n```", start)

    assert protocol[start:end] + b"\n" == canonical
