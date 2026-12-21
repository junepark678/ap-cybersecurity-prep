"""Check and print the offline SAT study collection using the shared study renderer."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

from markdown_it.tree import SyntaxTreeNode as Node

from apcy.pdf import render
from apcy.pdf.report import ERRORS
from apcy.pdf.study import MARKDOWN, documents
from apcy.study import _plain_text
from apcy.svg_safe import check_svg
from apcy.yamlio import read_guide_text

ROOT = Path("study-sat")
PROFILE = Path("profiles/sat/1.json")
README = Path("README.md")
ROLES = ("guides", "practice", "answers")
DOMAIN_ID = re.compile(r"[A-Z]+(?:-[A-Z]+)*")


def load_profile(path: Path = PROFILE) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    domains = data["domains"]
    if not isinstance(domains, list) or len(domains) != 8:
        raise ValueError(f"{path}: expected eight SAT domains")
    seen: set[str] = set()
    for domain in domains:
        domain_id = domain.get("id")
        skills = domain.get("skills")
        if not isinstance(domain_id, str) or not DOMAIN_ID.fullmatch(domain_id):
            raise ValueError(f"{path}: invalid domain ID {domain_id!r}")
        if domain_id in seen or not isinstance(skills, list) or not skills:
            raise ValueError(f"{path}: duplicate domain or empty skills for {domain_id}")
        seen.add(domain_id)
        skill_ids = [skill.get("id") for skill in skills]
        if any(
            not isinstance(item, str) or not item.startswith(domain_id + "-")
            for item in skill_ids
        ):
            raise ValueError(f"{path}: invalid skill IDs in {domain_id}")
        if len(set(skill_ids)) != len(skill_ids):
            raise ValueError(f"{path}: duplicate skill IDs in {domain_id}")
    if sum(len(domain["skills"]) for domain in domains) != 30:
        raise ValueError(f"{path}: expected 30 SAT skills")
    return domains


def page(root: Path, source: Path) -> list[Node]:
    nodes = Node(MARKDOWN.parse(read_guide_text(root / source))).children
    if not nodes or nodes[0].tag != "h1" or any(node.tag == "h1" for node in nodes[1:]):
        raise ValueError(f"{source}: expected one opening title")
    return nodes


def link_targets(nodes: list[Node]) -> set[str]:
    return {node.attrs["href"] for block in nodes for node in block.walk() if node.type == "link"}


def headings(nodes: list[Node], source: Path) -> list[str]:
    found = []
    for node in nodes[1:]:
        if node.tag == "h2":
            found.append(_plain_text(node.children[0].token))
    if any(node.tag in {"h3", "h4", "h5", "h6"} for node in nodes):
        raise ValueError(f"{source}: use only a title and skill headings")
    return found


def books_for(domains: list[dict]) -> dict[str, tuple[Path, ...]]:
    books = {}
    names = {"guides": "guide", "practice": "practice", "answers": "answers"}
    for domain in domains:
        slug = domain["id"].lower()
        for role in ROLES:
            books[f"{names[role]}-{slug}"] = (Path(role, f"{slug}.md"),)
    return books


def check_collection(root: Path = ROOT, profile: Path = PROFILE) -> tuple[dict, int]:
    domains = load_profile(profile)
    books = books_for(domains)
    readme = page(root, README)
    targets = link_targets(readme)
    guide_paths = {f"guides/{d['id'].lower()}.md" for d in domains}
    practice_paths = {f"practice/{d['id'].lower()}.md" for d in domains}
    if not guide_paths <= targets or not practice_paths <= targets:
        raise ValueError("README.md: link all eight guides and all eight worksheets")

    # README is intentionally a reader-facing index, not a printable booklet. Validate the
    # printable pages with the shared composer after removing only their back-links to it.
    with tempfile.TemporaryDirectory(prefix="apcy-sat-study-") as temporary:
        printable = Path(temporary) / "study-sat"
        shutil.copytree(root, printable)
        for _, sources in books.items():
            source = printable / sources[0]
            text = source.read_text(encoding="utf-8")
            text = re.sub(r"\[[^\]]+\]\(\.\./README\.md\)", "Collection", text)
            source.write_text(text, encoding="utf-8")
        docs = documents(printable, books, keep_sections=True)

    covered = 0
    for domain in domains:
        slug = domain["id"].lower()
        for role in ROLES:
            source = Path(role, f"{slug}.md")
            nodes = page(root, source)
            actual = headings(nodes, source)
            ids = [value.split(maxsplit=1)[0] for value in actual]
            expected_ids = [skill["id"] for skill in domain["skills"]]
            if ids != expected_ids:
                details = ", ".join(expected_ids)
                raise ValueError(f"{source}: expected profile skill headings in order: {details}")
            if f"../{README.as_posix()}" not in link_targets(nodes):
                raise ValueError(f"{source}: link README.md")
            if role == "guides" and f"../practice/{slug}.md" not in link_targets(nodes):
                raise ValueError(f"{source}: link matching practice page")
            answer_links = {
                target for target in link_targets(nodes)
                if "/answers/" in target or target.startswith("answers/")
            }
            if role == "practice":
                if f"../answers/{slug}.md" not in answer_links:
                    raise ValueError(f"{source}: link matching answers page")
                if answer_links != {f"../answers/{slug}.md"}:
                    raise ValueError(f"{source}: link only its matching answers page")
            elif answer_links:
                raise ValueError(f"{source}: only practice may link answers")
        covered += len(domain["skills"])

    for name, doc in docs.items():
        for target, _ in doc.links:
            if target.startswith("answers-") and not name.startswith("practice-"):
                raise ValueError(f"{name}: answer keys are linked only from practice")
        for source in sorted(doc.figures):
            figure = (root / source).resolve()
            if not figure.is_relative_to(root.resolve()):
                raise ValueError(f"{source}: figure leaves the collection")
            check_svg(figure.read_bytes(), source)
    return books, covered


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="apcy study-sat")
    commands = parser.add_subparsers(dest="action", required=True)
    check = commands.add_parser("check", help="check profile coverage and offline pages")
    check.add_argument("--complete", action="store_true", help="require all 30 profile skills")
    pdf = commands.add_parser("render", help="build or check printable PDFs")
    pdf.add_argument("-o", "--output", required=True, type=Path)
    pdf.add_argument("--paper", choices=("a4", "letter"), default="a4")
    pdf.add_argument("--check", action="store_true", help="inspect existing output")
    args = parser.parse_args(argv)
    try:
        books, covered = check_collection(ROOT, PROFILE)
        print(f"SAT study coverage: {covered}/30 skills")
        if args.action == "check":
            return int(args.complete and covered != 30)
        with tempfile.TemporaryDirectory(prefix="apcy-sat-render-") as temporary:
            printable = Path(temporary) / "study-sat"
            shutil.copytree(ROOT, printable)
            for _, sources in books.items():
                source = printable / sources[0]
                text = source.read_text(encoding="utf-8")
                text = re.sub(r"\[[^\]]+\]\(\.\./README\.md\)", "Collection", text)
                source.write_text(text, encoding="utf-8")
            return render(printable, args.output, args.paper, args.check, study_sources=books)
    except (*ERRORS, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"SAT study: {error}", file=sys.stderr)
        return 1
