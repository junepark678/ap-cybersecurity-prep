"""Pin the production contracts reviewed under #24, including comments and ordering."""

from hashlib import sha256
from pathlib import Path

# Changes require a tracker decision. See docs/drafting/README.md.
EXPECTED = {
    "exam-1.yaml": "e4be0a13891b76c4d21888438ef470be4acc8cffda51ab77232d7d6206a6c41c",
    "exam-2.yaml": "c7448373bca21992445e4e6c66791169d812be4329fe894dc8cc939f699e3ad0",
    "exam-3.yaml": "6f1f5aa29af7ca71f972e366f999d4fcb0a5b61e8ec26d385159236e0d66dab5",
    "exam-4.yaml": "c1c885b2d18740a40bcf5446ede6a7bd15d91ce44ae687eebf942d30ad97e21b",
    "exam-5.yaml": "541ee92185c19a7dc3ce9777e9031d345a8de9d5b7e4eb715fa3dbe2f60f1732",
    "frq-matrix.yaml": "1fc993709b86509e16bd5d22c41776e7990edaab6025f0507158cf2b45629515",
    "vocab.yaml": "63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257",
    "README.md": "f2c87703e8e535e41670583364a175e4b8aa6c81ce8d0f88e97d5a7be5d39b5d",
}


def test_blueprint_contracts_match_reviewed_hashes() -> None:
    root = Path("blueprints")
    actual = {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in [*root.glob("*.yaml"), root / "README.md"]
    }
    assert actual == EXPECTED, "Blueprint drift. Follow docs/drafting/README.md before repinning."
