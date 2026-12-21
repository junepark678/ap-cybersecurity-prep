"""Shared Markdown section helpers for study collections."""

from __future__ import annotations

import re
from pathlib import Path

from markdown_it.tree import SyntaxTreeNode as Node

from apcy.pdf.study import MARKDOWN
from apcy.study import _plain_text
from apcy.yamlio import read_guide_text

LITERAL_MATH_COMMAND = re.compile(r"\\[A-Za-z]+")


def heading(node: Node) -> str:
    return _plain_text(node.children[0].token)


def links(nodes: list[Node]) -> set[str]:
    return {
        node.attrs["href"]
        for parent in nodes
        for node in parent.walk()
        if node.type == "link"
    }


def split_sections(
    nodes: list[Node], tag: str, source: Path,
) -> tuple[list[Node], dict[str, list[Node]]]:
    intro: list[Node] = []
    parts: dict[str, list[Node]] = {}
    body = intro
    for node in nodes:
        if node.tag == tag:
            title = heading(node)
            if title in parts:
                raise ValueError(f"{source}: repeated heading {title!r}")
            body = parts[title] = []
        else:
            body.append(node)
    return intro, parts


def page(root: Path, source: Path, *, include_title: bool = False) -> list[Node]:
    nodes = Node(MARKDOWN.parse(read_guide_text(root / source))).children
    if not nodes or nodes[0].tag != "h1" or any(node.tag == "h1" for node in nodes[1:]):
        raise ValueError(f"{source}: expected one opening title")
    for node in (child for block in nodes for child in block.walk()):
        if node.type == "text" and LITERAL_MATH_COMMAND.search(node.content):
            raise ValueError(f"{source}: math command in prose requires math delimiters")
        if node.type == "image" and not node.content.strip():
            raise ValueError(f"{source}: diagram needs alternative text")
    return nodes if include_title else nodes[1:]


def require_body(nodes: list[Node], where: str) -> None:
    def teaches(node: Node) -> bool:
        if node.type in {"link", "image"}:
            return False
        if node.type in {"text", "code_inline", "print_math"}:
            return any(c.isalnum() for c in node.content)
        return any(teaches(child) for child in node.children)

    content_types = {"paragraph", "bullet_list", "ordered_list", "table"}
    if not any(node.type in content_types and teaches(node) for node in nodes):
        raise ValueError(f"{where}: add content")
