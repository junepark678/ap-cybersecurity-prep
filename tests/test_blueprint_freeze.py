"""Pin the production contracts reviewed under #24, including comments and ordering."""

from hashlib import sha256
from pathlib import Path

# Changes require a tracker decision. See docs/drafting/README.md.
EXPECTED = {
    "exam-1.yaml": "e4be0a13891b76c4d21888438ef470be4acc8cffda51ab77232d7d6206a6c41c",
    "exam-2.yaml": "c7448373bca21992445e4e6c66791169d812be4329fe894dc8cc939f699e3ad0",
    "exam-3.yaml": "7966ff73d85d1723e9daf6498b6e99e982d6dc6e5080ca2be18bd29819a6292f",
    "exam-4.yaml": "26c9877129b412115be59319fefd47381b0a6c60c7934f37e13cc5725e058c13",
    "exam-5.yaml": "fe92eaee9c598f09170c08cfd676b18caa84ceebbbe4d9b8e639ba3c84fdce5e",
    "frq-matrix.yaml": "1fc993709b86509e16bd5d22c41776e7990edaab6025f0507158cf2b45629515",
    "vocab.yaml": "63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257",
    "README.md": "b04db4a59939d6e61604699297dfc37934dec851088a8fb5374e1f5aee02b969",
}


def test_blueprint_contracts_match_reviewed_hashes() -> None:
    root = Path("blueprints")
    actual = {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in [*root.glob("*.yaml"), root / "README.md"]
    }
    assert actual == EXPECTED, "Blueprint drift. Follow docs/drafting/README.md before repinning."
