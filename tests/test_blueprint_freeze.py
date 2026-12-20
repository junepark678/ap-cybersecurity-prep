"""Pin the production contracts reviewed under #24, including comments and ordering."""

from hashlib import sha256
from pathlib import Path

# Changes require a tracker decision. See docs/drafting/README.md.
EXPECTED = {
    "exam-1.yaml": "664a0114138c42cfcc7bbff0aa890519240d0ec35006c755e3a130ea8e80fce7",
    "exam-2.yaml": "233b36b5ddc00b9aeafedb107c7a769ee65683fdff9fe5d80e1548d25636ad69",
    "exam-3.yaml": "7e8bcd9ec09dadcf3732ca26500cd0b7bb77c6b78b00b8153b2cdbd52acbf7a7",
    "exam-4.yaml": "829266f0eab89d8cda56a2fcc282687b7ca564a7808e293a5887b21d1a27b3d4",
    "exam-5.yaml": "8411ec4f610774cdd93eb31c5a33f55ca800824ddee165e0b92276af4d0a7b6f",
    "frq-matrix.yaml": "7b8847274198cb1ec1d37c3cff9719888148fc805fbd5bdd4a3941a4119a5972",
    "vocab.yaml": "63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257",
    "README.md": "82bb54361efcd5d7d696843b7d2e0d29e63ec0536f47ca4e129c59bb32cdcd1f",
}


def test_blueprint_contracts_match_reviewed_hashes() -> None:
    root = Path("blueprints")
    actual = {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in [*root.glob("*.yaml"), root / "README.md"]
    }
    assert actual == EXPECTED, "Blueprint drift. Follow docs/drafting/README.md before repinning."
