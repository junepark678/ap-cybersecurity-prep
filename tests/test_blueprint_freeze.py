"""Pin the production contracts reviewed under #24, including comments and ordering."""

from hashlib import sha256
from pathlib import Path

# Changes require a tracker decision. See docs/drafting/README.md.
EXPECTED = {
    "exam-1.yaml": "e4be0a13891b76c4d21888438ef470be4acc8cffda51ab77232d7d6206a6c41c",
    "exam-2.yaml": "8ac6ed838dbf31cd12b5bddfa69f2083d6b67bf05eb243db8491abd212443e0c",
    "exam-3.yaml": "04a2f8eb8abc9b8f595edde887cc9dfb9280e331e54a5e8ca2626239f675ad3b",
    "exam-4.yaml": "d245041d35741f3b99a4a54c4e0f0a6adfe3bdd788bbd3e69b89c98239f9e641",
    "exam-5.yaml": "ff1fbfbd9a8b42b816fb08c0c69606114ec35d193af843e3f4d21d151bdb52c5",
    "frq-matrix.yaml": "0bda6669ca6945d8b66e8a7eeb0bf9ebf45976807e9e153d13c011e9b0c2418c",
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
