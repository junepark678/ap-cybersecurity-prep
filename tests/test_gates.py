"""The gate runner: every gate runs, failures are kept and ``wait`` orders dependent gates."""

import sys
from pathlib import Path

import pytest
from apcy import gates


def register(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, *scripts: str) -> None:
    lines = []
    for number, script in enumerate(scripts):
        if script == "wait":
            lines.append(script)
            continue
        (tmp_path / f"g{number}.py").write_text(script, encoding="utf-8")
        lines.append(f"{sys.executable} g{number}.py")
    (tmp_path / "registry").mkdir()
    (tmp_path / "registry/gates.txt").write_text("# gates\n\n" + "\n".join(lines) + "\n")
    monkeypatch.chdir(tmp_path)


def test_output_is_whole_and_in_file_order(tmp_path, monkeypatch, capfd):
    register(
        tmp_path,
        monkeypatch,
        "import pathlib, time\n"
        "print('slow starts', flush=True)\n"
        "while not pathlib.Path('fast-done').exists():\n"
        "    time.sleep(0.01)\n"
        "print('slow ends')\n",
        "import pathlib\nprint('fast')\npathlib.Path('fast-done').touch()\n",
    )
    assert gates.main() == 0
    out = capfd.readouterr().out
    output, table = out.split("Gate seconds:")
    assert table.count("  ok  ") == 2
    assert [line for line in output.splitlines() if not line.startswith("+ ")] == [
        "slow starts",
        "slow ends",
        "fast",
    ]


def test_a_failure_is_reported_after_later_gates_pass(tmp_path, monkeypatch, capfd):
    register(
        tmp_path,
        monkeypatch,
        "print('fine')",
        "import sys\nsys.exit('broken gate')",
        "raise SystemExit(5)",
        "wait",
        "print('still runs')",
    )
    assert gates.main() == 1
    out = capfd.readouterr().out
    assert "broken gate" in out and "still runs" in out


def test_wait_finishes_the_gates_above_first(tmp_path, monkeypatch):
    register(
        tmp_path,
        monkeypatch,
        "import pathlib, time\ntime.sleep(0.3)\npathlib.Path('written').touch()\n",
        "wait",
        "import pathlib, sys\nsys.exit(not pathlib.Path('written').exists())\n",
    )
    assert gates.main() == 0


def test_a_killed_gate_is_a_failure(tmp_path, monkeypatch, capfd):
    register(
        tmp_path,
        monkeypatch,
        "import os, signal\nos.kill(os.getpid(), signal.SIGKILL)\n",
        "print('fine')",
    )
    assert gates.main() != 0
    assert "failed" in capfd.readouterr().out
