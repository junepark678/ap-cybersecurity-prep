"""Compatibility entry point for the production BC bank manifest tool."""

from apcy.bc_bank_manifest import (
    BATCH,
    ROOT,
    build_manifest,
    check_artifacts,
    entry,
    main,
    package_inventory,
    print_paths,
    read_proof,
    relative,
    sha256,
)

__all__ = [
    "BATCH", "ROOT", "build_manifest", "check_artifacts", "entry", "main",
    "package_inventory", "print_paths", "read_proof", "relative", "sha256",
]

if __name__ == "__main__":
    raise SystemExit(main())
