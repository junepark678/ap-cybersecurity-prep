"""Pin the production contracts reviewed under #24, including comments and ordering."""

from hashlib import sha256
from pathlib import Path

# Changes require a tracker decision. See docs/drafting/README.md.
EXPECTED = {
    "exam-1.yaml": "9dd3cc81d3c785da8d7caba7ef82ffcaf985a422082c01cd9bd7767c2c4b7c07",
    "exam-2.yaml": "233b36b5ddc00b9aeafedb107c7a769ee65683fdff9fe5d80e1548d25636ad69",
    "exam-3.yaml": "7e8bcd9ec09dadcf3732ca26500cd0b7bb77c6b78b00b8153b2cdbd52acbf7a7",
    "exam-4.yaml": "cfded8942860d69d805a2cbab2e99c258363a3accdbf06981180f00ffe55aeb0",
    "exam-5.yaml": "1367688cda1284b86f7718f4351e62789aa4ce5fb36935da6269fedd4a79d252",
    "frq-matrix.yaml": "5fe3a56eb3c17429e9da0472d107e02c385098290ec89b0c41e2f8fb88acba4c",
    "vocab.yaml": "63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257",
    "README.md": "b4ded929fa1d0ccfa4c15611f6f2c5c870428e38d155fe2bf21f2ac00ba657d2",
}


def test_blueprint_contracts_match_reviewed_hashes() -> None:
    root = Path("blueprints")
    actual = {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in [*root.glob("*.yaml"), root / "README.md"]
    }
    assert actual == EXPECTED, "Blueprint drift. Follow docs/drafting/README.md before repinning."
