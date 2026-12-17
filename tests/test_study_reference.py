"""Check examples as printed in the two reference sheets."""

import hashlib
import re
import subprocess
from pathlib import Path

import pytest
import yaml
from apcy.example_grammar import validate_argv
from apcy.study import _parse_block, parse_guide

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "study/reference"
CRYPTO = REFERENCE / "crypto-and-hashing.md"
LOGS = REFERENCE / "log-indicators.md"


def test_printed_unit_five_commands() -> None:
    unit = yaml.safe_load((ROOT / "specs/framework/unit-5.yaml").read_text())
    text = CRYPTO.read_text()
    for topic in unit["topics"]:
        for objective in topic["learning_objectives"]:
            for entry in objective["essential_knowledge"]:
                for command in entry["commands"]:
                    # The sheet uses an extensionless filename for the ciphertext.
                    assert command.replace("test.enc", "cipher") in text, entry["id"]


@pytest.mark.parametrize("step", ["-e", "-encrypt"], ids=["AES", "RSA"])
def test_printed_round_trip(step: str, tmp_path: Path) -> None:
    blocks = [_parse_block(block.content, tmp_path) for block, _ in parse_guide(CRYPTO).pairs]
    (commands,) = [block for block in blocks if any(step in args for args in block)]
    for args in commands:
        validate_argv(args, tmp_path)
        subprocess.run(
            args,
            cwd=tmp_path,
            env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"},
            stdin=subprocess.DEVNULL,
            capture_output=True,
            check=True,
            timeout=5,
        )
    original = (tmp_path / "test").read_bytes()
    assert len(original) == 16
    assert (tmp_path / "cipher").read_bytes() not in (b"", original)
    assert (tmp_path / "restored").read_bytes() == original


def test_printed_hash_outputs() -> None:
    digest = hashlib.sha256(b"").hexdigest()
    outputs = [
        fence.content.strip()
        for fence in parse_guide(CRYPTO).fences
        if re.match(r"[0-9a-fA-F]{64}", fence.content)
    ]
    assert outputs == [f"{digest}  testfile", f"{digest}  testfile", digest.upper()]


def test_printed_log_rows_match_calibration() -> None:
    formats = yaml.safe_load((ROOT / "specs/calibration.yaml").read_text())["formats"]
    excerpts = [(block.info, block.content.splitlines()) for block in parse_guide(LOGS).fences]

    # ARP replies are in the second column, alongside their inventory annotations.
    table = LOGS.read_text().split("| Inventory check | ARP reply |\n")[1].split("\n\n")[0]
    replies = [row.split("|")[2].strip(" `") for row in table.splitlines()[1:]]
    assert len(replies) == 3
    excerpts.append(("arp_log", replies))

    assert {family for family, _ in excerpts} == {name for name in formats if "_log" in name}
    for family, rows in excerpts:
        spec = formats[family]
        assert rows
        for number, row in enumerate(rows, 1):
            assert re.fullmatch(spec["grammar"], row), (family, row)
            if spec["row_numbering"] == "one-based prefix":
                assert row.startswith(f"{number} - "), row
