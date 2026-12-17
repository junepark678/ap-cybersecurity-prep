"""Pin the production contracts reviewed under #24, including comments and ordering."""

from hashlib import sha256
from pathlib import Path

# Changes require a tracker decision. See docs/drafting/README.md.
EXPECTED = {
    "exam-1.yaml": "28a99c54cd499ca04cae62aafef0c2477830e7874420308bce861268eace76c4",
    "exam-2.yaml": "deb50f87ade724d5a23db4c5f3b610c9d07d96514c9511fa54963b1040046a2c",
    "exam-3.yaml": "d1262d12a1167060937bde524aaf6a2279b8ef05f528b92f871acd46e8a72a17",
    "exam-4.yaml": "be883a32b727d437d6fc54601377db890ec5f31d11258a27e33fcb3743d1d50a",
    "exam-5.yaml": "64e0736b4720a17c95831bb4fb142affd09106fbd47514a9528138f9123dbc92",
    "frq-matrix.yaml": "2e63a5ffe983720b7223c0c36d8fc250e7ef20b5c5d3a2a4c83a9a07236f2f5d",
    "vocab.yaml": "63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257",
}


def test_blueprint_contracts_match_reviewed_hashes() -> None:
    actual = {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in Path("blueprints").glob("*.yaml")
    }
    assert actual == EXPECTED, "Blueprint drift. Follow docs/drafting/README.md before repinning."
