"""Pin the production contracts reviewed under #24, including comments and ordering."""

from hashlib import sha256
from pathlib import Path

# Changes require a tracker decision. See docs/drafting/README.md.
EXPECTED = {
    "exam-1.yaml": "d24f4576a656dce819b686f5ab3759fa1128f09ca4b53b1c05400b9c36cca178",
    "exam-2.yaml": "c7448373bca21992445e4e6c66791169d812be4329fe894dc8cc939f699e3ad0",
    "exam-3.yaml": "36d1d075f9fe11bb6903f6f7a5890758379ec4e5ffd7d8e26d023a327e8b7ef3",
    "exam-4.yaml": "cfded8942860d69d805a2cbab2e99c258363a3accdbf06981180f00ffe55aeb0",
    "exam-5.yaml": "9e8ea46e7e04cd24098f0c59cc0ef83aa183df861aeee39a06fc06d5c1bfbe6f",
    "frq-matrix.yaml": "5fe3a56eb3c17429e9da0472d107e02c385098290ec89b0c41e2f8fb88acba4c",
    "vocab.yaml": "63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257",
    "README.md": "a58aaa1941bbe1dac633134b68ae846f11ab4cffc6bcddbe997476fdb63c264f",
}


def test_blueprint_contracts_match_reviewed_hashes() -> None:
    root = Path("blueprints")
    actual = {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in [*root.glob("*.yaml"), root / "README.md"]
    }
    assert actual == EXPECTED, "Blueprint drift. Follow docs/drafting/README.md before repinning."
