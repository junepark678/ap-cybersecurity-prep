"""Preserve the published SAT bank verification command."""

from apcy.sat_bank_manifest import check_artifacts, expected_pdfs, main, read_proof

__all__ = ["check_artifacts", "expected_pdfs", "main", "read_proof"]

if __name__ == "__main__":
    raise SystemExit(main())
