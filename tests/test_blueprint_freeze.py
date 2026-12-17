"""Pin the production contracts reviewed under #24, including comments and ordering."""

from hashlib import sha256
from pathlib import Path

# Changes require a tracker decision. See docs/drafting/README.md.
EXPECTED = {
    "exam-1.yaml": "aff2e8f65ace5c818cebce9632597c321c772b68eb3c0668ea6239adfc126ddb",
    "exam-2.yaml": "8ac6ed838dbf31cd12b5bddfa69f2083d6b67bf05eb243db8491abd212443e0c",
    "exam-3.yaml": "d554ab330eeb615345d0baec0a76110c3397117a6c4c7cf524aaef71f10a73e7",
    "exam-4.yaml": "928038275ff83dc8c7b3cfeb88fe721dcf93d13def567222f5ffa9d8bddd9172",
    "exam-5.yaml": "ff1fbfbd9a8b42b816fb08c0c69606114ec35d193af843e3f4d21d151bdb52c5",
    "frq-matrix.yaml": "2e63a5ffe983720b7223c0c36d8fc250e7ef20b5c5d3a2a4c83a9a07236f2f5d",
    "vocab.yaml": "63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257",
    "README.md": "4813b967b6a45aa1ae081c37ae5bc11c82b9b167825b632f38db5e28dec1f946",
}


def test_blueprint_contracts_match_reviewed_hashes() -> None:
    root = Path("blueprints")
    actual = {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in [*root.glob("*.yaml"), root / "README.md"]
    }
    assert actual == EXPECTED, "Blueprint drift. Follow docs/drafting/README.md before repinning."
