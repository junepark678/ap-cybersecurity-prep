"""Pin the production contracts reviewed under #24, including comments and ordering."""

from hashlib import sha256
from pathlib import Path

# Changes require a tracker decision. See docs/drafting/README.md.
EXPECTED = {
    "exam-1.yaml": "664a0114138c42cfcc7bbff0aa890519240d0ec35006c755e3a130ea8e80fce7",
    "exam-2.yaml": "233b36b5ddc00b9aeafedb107c7a769ee65683fdff9fe5d80e1548d25636ad69",
    "exam-3.yaml": "7e8bcd9ec09dadcf3732ca26500cd0b7bb77c6b78b00b8153b2cdbd52acbf7a7",
    "exam-4.yaml": "cfded8942860d69d805a2cbab2e99c258363a3accdbf06981180f00ffe55aeb0",
    "exam-5.yaml": "5f215563b9499b5f58e9a6435f92e0d967bca0de3f51ea31246bcd94c602ad28",
    "frq-matrix.yaml": "8c9a4a1741218b6b610991d183166e2d6562fcfdfaa76adea4659f5f73be9721",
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
