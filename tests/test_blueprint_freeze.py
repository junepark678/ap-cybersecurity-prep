"""Pin the production contracts reviewed under #24, including comments and ordering."""

from hashlib import sha256
from pathlib import Path

# Changes require a tracker decision. See docs/drafting/README.md.
EXPECTED = {
    "exam-1.yaml": "c8fbdbd566999d33ad255c91d1078f4f4a712c88722a7bbf04dad26267f04d9f",
    "exam-2.yaml": "8ac6ed838dbf31cd12b5bddfa69f2083d6b67bf05eb243db8491abd212443e0c",
    "exam-3.yaml": "04a2f8eb8abc9b8f595edde887cc9dfb9280e331e54a5e8ca2626239f675ad3b",
    "exam-4.yaml": "928038275ff83dc8c7b3cfeb88fe721dcf93d13def567222f5ffa9d8bddd9172",
    "exam-5.yaml": "ff1fbfbd9a8b42b816fb08c0c69606114ec35d193af843e3f4d21d151bdb52c5",
    "frq-matrix.yaml": "2e63a5ffe983720b7223c0c36d8fc250e7ef20b5c5d3a2a4c83a9a07236f2f5d",
    "vocab.yaml": "63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257",
    "README.md": "b8751e8615af4d622c4a09a7342754dee44daf746043dbdf9babfb1665bd03b6",
}


def test_blueprint_contracts_match_reviewed_hashes() -> None:
    root = Path("blueprints")
    actual = {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in [*root.glob("*.yaml"), root / "README.md"]
    }
    assert actual == EXPECTED, "Blueprint drift. Follow docs/drafting/README.md before repinning."
