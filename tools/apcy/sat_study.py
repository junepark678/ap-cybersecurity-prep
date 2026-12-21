"""Check and print the offline SAT study collection using the shared study renderer."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from apcy.pdf import render
from apcy.pdf.report import ERRORS
from apcy.pdf.study import documents
from apcy.study import _slug
from apcy.study_sections import heading as section_heading
from apcy.study_sections import links, page, require_body, split_sections
from apcy.svg_safe import check_svg

ROOT = Path("study-sat")
PROFILE = Path("profiles/sat/1.json")
PLAN = Path("plan.md")
ROLES = ("guides", "practice", "answers")
SETS = ("mixed", "mixed-two", "graphing", "regression", "reference")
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


def books_for(domains: list[dict]) -> dict[str, tuple[Path, ...]]:
    books = {"plan": (PLAN,)}
    names = {"guides": "guide", "practice": "practice", "answers": "answers"}
    for domain in domains:
        slug = domain["id"].lower()
        for role in ROLES:
            books[f"{names[role]}-{slug}"] = (Path(role, f"{slug}.md"),)
    return books


def check_collection(root: Path = ROOT, profile: Path = PROFILE) -> tuple[dict, int]:
    domains = load_profile(profile)
    books = books_for(domains)
    for slug in SETS:
        student = Path("sets", f"{slug}.md")
        key = Path("answers", f"{slug}.md")
        has_student, has_key = (root / student).is_file(), (root / key).is_file()
        if has_student != has_key:
            raise ValueError(f"{student}: set and matching worked key must both exist")
        if has_student:
            books[f"set-{slug}"] = (student,)
            books[f"set-answers-{slug}"] = (key,)
    plan = page(root, PLAN)
    targets = links(plan)
    guide_paths = {f"guides/{d['id'].lower()}.md" for d in domains}
    practice_paths = {f"practice/{d['id'].lower()}.md" for d in domains}
    if not guide_paths <= targets or not practice_paths <= targets:
        raise ValueError("plan.md: link all eight guides and all eight worksheets")
    if any("answers/" in target or target.startswith("answers-") for target in targets):
        raise ValueError("plan.md: answer keys are linked only from practice")
    set_paths = {f"sets/{slug}.md" for slug in SETS if f"set-{slug}" in books}
    if not set_paths or not set_paths <= targets:
        raise ValueError("plan.md: link all registered sets")

    # The print renderer flattens headings, so links there are missing from doc.links.
    for (source,) in books.values():
        for block in page(root, source, include_title=True):
            if any(child.type == "heading" and links([child]) for child in block.walk()):
                raise ValueError(f"{source}: put links in the body, outside headings")
    docs = documents(root, books, keep_sections=True)
    covered = 0
    for domain in domains:
        slug = domain["id"].lower()
        # Worksheet headings can use scenario names instead of the guide's topic labels.
        practice_targets = {}
        for role in ("practice", "guides", "answers"):
            source = Path(role, f"{slug}.md")
            nodes = page(root, source)
            if role == "practice" and any(
                child.type == "heading" and (child is not block or child.tag != "h2")
                for block in nodes
                for child in block.walk()
            ):
                raise ValueError(f"{source}: unexpected subheading on practice page")
            if any(node.tag in {"h4", "h5", "h6"} for node in nodes):
                raise ValueError(f"{source}: use only a title, skill headings and subheadings")
            _, sections = split_sections(nodes, "h2", source)
            actual = list(sections)
            ids = [value.partition(" ")[0] for value in actual]
            expected_ids = [skill["id"] for skill in domain["skills"]]
            if ids != expected_ids:
                details = ", ".join(expected_ids)
                raise ValueError(f"{source}: expected profile skill headings in order: {details}")
            if f"../{PLAN.as_posix()}" not in links(nodes):
                raise ValueError(f"{source}: link plan.md")
            answer_links = {
                target for target in links(nodes)
                if "/answers/" in target or target.startswith("answers/")
            }
            if role == "practice":
                if f"../answers/{slug}.md" not in answer_links:
                    raise ValueError(f"{source}: link matching answers page")
                if answer_links != {f"../answers/{slug}.md"}:
                    raise ValueError(f"{source}: link only its matching answers page")
            elif answer_links:
                raise ValueError(f"{source}: only practice may link answers")
            for skill_id, (heading, body) in zip(ids, sections.items(), strict=True):
                where = f"{source} / {heading}"
                require_body(body, where)
                if role == "practice":
                    practice_targets[skill_id] = f"../practice/{slug}.md#{_slug(heading)}"
                if role == "guides":
                    subintro, parts = split_sections(body, "h3", source)
                    require_body(subintro, where)
                    worked = {"Worked example", "Worked model"} & parts.keys()
                    error = {"Error check", "Error correction"} & parts.keys()
                    if len(worked) != 1 or len(error) != 1:
                        raise ValueError(
                            f"{where}: require a Worked example or Worked model and "
                            "an Error check or Error correction section"
                        )
                    for title, content in parts.items():
                        require_body(content, f"{where} / {title}")
                    if practice_targets[skill_id] not in links(body):
                        raise ValueError(f"{where}: link the matching practice prompt")
        covered += len(domain["skills"])

    for slug in SETS:
        if f"set-{slug}" not in books:
            continue
        source = Path("sets", f"{slug}.md")
        nodes = page(root, source)
        if any(node.tag in {"h4", "h5", "h6"} for node in nodes):
            raise ValueError(f"{source}: use only a title and task sections")
        if any(
            node.tag in {"h2", "h3"}
            and re.search(
                r"worked\s+answers?|answers?|answer\s+keys?|solutions?",
                section_heading(node),
                re.I,
            )
            for block in nodes
            for node in block.walk()
            if node.type == "heading"
        ):
            raise ValueError(f"{source}: worked-answer headings belong in the matching key")
        answer = f"../answers/{slug}.md"
        # The renderer resolves relative paths and retains repeated links in order.
        key_links = [
            target for target, _ in docs[f"set-{slug}"].links
            if target.startswith(("answers-", "set-answers-"))
        ]
        if key_links != [f"set-answers-{slug}"]:
            raise ValueError(f"{source}: link only its matching worked key once")
        last = nodes[-1] if nodes else None
        inline = last.children[-1] if last and last.children else None
        if not inline or inline.type != "inline" or not inline.children:
            raise ValueError(f"{source}: matching worked key link must be at the end")
        final = inline.children[-1]
        if final.type != "link" or final.attrs.get("href") != answer:
            raise ValueError(f"{source}: matching worked key link must be at the end")
        for path in (source, Path("answers", f"{slug}.md")):
            _, sections = split_sections(page(root, path), "h2", path)
            if not sections:
                raise ValueError(f"{path}: add task sections")
            for title, body in sections.items():
                _, tasks = split_sections(body, "h3", path)
                for label, content in (tasks or {title: body}).items():
                    require_body(content, f"{path} / {label}")

    for name, doc in docs.items():
        for target, _ in doc.links:
            if target.startswith("set-answers-") and target.replace("set-answers-", "set-") != name:
                raise ValueError(f"{name}: link a set key only from its matching worksheet")
            if target.startswith("answers-") and target.replace("answers-", "practice-") != name:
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
            complete_sets = all(f"set-{slug}" in books for slug in SETS)
            if args.complete and not complete_sets:
                print(
                    "SAT study: --complete requires all five sets and worked keys",
                    file=sys.stderr,
                )
                return 1
            return int(args.complete and covered != 30)
        return render(ROOT, args.output, args.paper, args.check, study_sources=books)
    except (*ERRORS, OSError, ValueError, json.JSONDecodeError) as error:
        print(f"SAT study: {error}", file=sys.stderr)
        return 1
