"""Run the drafting checks on production exams, including those without a manifest."""

from pathlib import Path

from apcy import validate, verify
from apcy.blueprint_cli import conform_command, keys_command
from apcy.blueprint_constants import QUESTIONS
from apcy.pdf.documents import page_breaks
from apcy.yamlio import LoadError


def draft_gate() -> int:
    drafts = []
    with_items = []
    failed = False
    for root in sorted(Path("exams").glob("exam-[0-9]*")):
        if not root.is_dir():
            continue
        records = [
            p for p in root.rglob("*") if p.suffix.lower() in {".yaml", ".yml"} and p.is_file()
        ]
        for path in sorted(records):
            if path == root / "layout.yaml":
                try:
                    page_breaks(path, QUESTIONS)
                except (LoadError, ValueError) as error:
                    print(error)
                    failed = True
                continue
            if path in (root / "manifest.yaml", root / "frq.yaml"):
                continue
            if path.parent in (root / "items", root / "stimuli") and path.suffix == ".yaml":
                continue
            print(
                f"{path}: unexpected draft record path; use manifest.yaml, frq.yaml, "
                "layout.yaml, items/*.yaml or stimuli/*.yaml"
            )
            failed = True
        if not records and not (root / "package.json").exists():
            print(f"{root}: no draft records yet")
            continue
        # Conformance and key rules assume schema-valid records. A broken exam
        # must not prevent checks on the other forms.
        if validate.main([str(root)], partial=True):
            failed = True
            continue
        drafts.append(str(root))
        if any((root / "items").glob("*.yaml")):
            with_items.append(str(root))

    if with_items:
        failed |= bool(verify.main(with_items, partial=True))
    if drafts:
        failed |= bool(conform_command(drafts))
        failed |= bool(keys_command(["check", *drafts]))
    return int(failed)
