"""Pin the production contracts reviewed under #24, including comments and ordering."""

from hashlib import sha256
from pathlib import Path

# Changes require a tracker decision. See docs/drafting/README.md.
EXPECTED = {
    "exam-1.yaml": "c6cdc29da692b4bc5ecdfdff9be466877f31c9e499fb301d59baadbfba84fdc6",
    "exam-2.yaml": "868b363a359ea07a73fb00c8fd812b683847c1f77d65c0a7ca0a3cf170613ae2",
    "exam-3.yaml": "d1262d12a1167060937bde524aaf6a2279b8ef05f528b92f871acd46e8a72a17",
    "exam-4.yaml": "4202f48a1297109fe68c167d047c5386ddc83dd49a8fc3eee06127d1384369d7",
    "exam-5.yaml": "64e0736b4720a17c95831bb4fb142affd09106fbd47514a9528138f9123dbc92",
    "frq-matrix.yaml": "244a8e78bb01efcafa96c7ef93474f90ff9a001fc2617efa1ae482756fcbc37e",
    "vocab.yaml": "63246d4fea6e1a88837a3826a8b6917e428e5660bf495146b820f85c0a713257",
}


def test_blueprint_contracts_match_reviewed_hashes() -> None:
    actual = {
        path.name: sha256(path.read_bytes()).hexdigest()
        for path in Path("blueprints").glob("*.yaml")
    }
    assert actual == EXPECTED, "Blueprint drift. Follow docs/drafting/README.md before repinning."
