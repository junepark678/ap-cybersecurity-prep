"""Registry, safety and answer-style checks for fictional exam content."""

from __future__ import annotations

import ipaddress
import re
import sys
from pathlib import Path
from typing import Any

from apcy.yamlio import LoadError, load_yaml

ROOT = Path(".")
REGISTRY = ROOT / "registry/scenarios.yaml"
PRODUCTION_WORDS = {"council", "reviewer", "verify", "blueprint", "slot"}
ABSOLUTES = {"always", "never", "must", "only", "all", "none", "every", "impossible"}
ALLOWED_NETS = tuple(
    ipaddress.ip_network(value)
    for value in (
        "10.0.0.0/8",
        "172.16.0.0/12",
        "192.168.0.0/16",
        "192.0.2.0/24",
        "198.51.100.0/24",
        "203.0.113.0/24",
        "127.0.0.0/8",
        "2001:db8::/32",
    )
)
ALLOWED_DOMAINS = (
    "example",
    "test",
    "invalid",
    "localhost",
    "example.com",
    "example.net",
    "example.org",
)
TOKEN = re.compile(
    r"(?<![\w.-])(?:[A-Za-z0-9_-]+\.)+[A-Za-z]{2,}(?![\w.-])|\b(?:\d{1,3}\.){3}\d{1,3}\b|\b[A-Za-z0-9_-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)


def strings(value: Any):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for child in value.values():
            yield from strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from strings(child)


def files():
    for exam in sorted(Path("exams").glob("exam-*/")) + sorted(Path("exams/fixtures").glob("*/")):
        for path in sorted(exam.rglob("*.yaml")):
            if path.name == "manifest.yaml":
                continue
            yield ("fixtures" if exam.parent.name == "fixtures" else exam.name), path


def load_registry():
    data = load_yaml(REGISTRY)
    if not isinstance(data, dict) or not isinstance(data.get("namespaces"), dict):
        raise ValueError(f"{REGISTRY}: expected a namespaces mapping")
    return data["namespaces"]


def check_registry() -> int:
    errors = []
    try:
        namespaces = load_registry()
    except (LoadError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1
    owner = {}
    for namespace, entries in namespaces.items():
        for category, values in entries.items():
            if not isinstance(values, list):
                errors.append(f"{REGISTRY}: namespaces.{namespace}.{category}: expected list")
                continue
            for value in values:
                if value in owner and owner[value] != namespace:
                    errors.append(
                        f"{REGISTRY}: {value}: appears in namespaces {owner[value]} and {namespace}"
                    )
                owner[value] = namespace
    for namespace, path in files():
        try:
            data = load_yaml(path)
        except LoadError as exc:
            errors.append(str(exc))
            continue
        registered = set(strings(namespaces.get(namespace, {})))
        for value in set(strings(data)):
            if TOKEN.search(value) and value not in registered and namespace != "fixtures":
                for match in TOKEN.finditer(value):
                    token = match.group(0)
                    # Skip prose domains that are not identifiers and keep harvesting exact tokens.
                    if token not in registered and not token.endswith((".svg", ".txt")):
                        errors.append(f"{path}: {token}: artifact is not registered in {namespace}")
    return report(errors)


def report(errors: list[str]) -> int:
    for error in sorted(set(errors)):
        print(error, file=sys.stderr)
    if not errors:
        print("content lint passed")
    return bool(errors)


def safety() -> int:
    errors = []
    deny = set()
    deny_path = Path("registry/real-orgs-denylist.txt")
    if deny_path.exists():
        deny = {
            line.strip().casefold()
            for line in deny_path.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.startswith("#")
        }
    for _, path in files():
        try:
            data = load_yaml(path)
        except LoadError as exc:
            errors.append(str(exc))
            continue
        found = list(strings(data))
        for value in found:
            for match in TOKEN.finditer(value):
                token = match.group(0)
                host = token.rsplit("@", 1)[-1] if "@" in token else token
                try:
                    address = ipaddress.ip_address(host)
                    if not any(address in network for network in ALLOWED_NETS):
                        errors.append(f"{path}: {token}: address is outside reserved ranges")
                    continue
                except ValueError:
                    pass
                if "." in host and not host.endswith((".svg", ".txt")) and not any(
                    host == suffix or host.endswith("." + suffix) for suffix in ALLOWED_DOMAINS
                ):
                    errors.append(f"{path}: {token}: domain is outside reserved domains")
            if value.casefold() in deny:
                errors.append(f"{path}: {value}: organization is on real-org denylist")
            if any(
                ord(c) == 0xFFFD
                or 0xE000 <= ord(c) <= 0xF8FF
                or (ord(c) < 32 and c not in "\n\r\t")
                for c in value
            ):
                errors.append(f"{path}: text contains forbidden Unicode character")
    return report(errors)


def flatten(blocks: Any) -> str:
    return " ".join(strings(blocks))


def style() -> int:
    errors = []
    by_exam: dict[str, list[tuple[bool, Path]]] = {}
    for exam, path in files():
        if path.parent.name != "items":
            continue
        try:
            data = load_yaml(path)
        except LoadError as exc:
            errors.append(str(exc))
            continue
        opts = data.get("options", {})
        lengths = {key: len(flatten(value)) for key, value in opts.items()}
        texts = {key: flatten(value).casefold() for key, value in opts.items()}
        joined = " ".join(texts.values())
        if "all of the above" in joined or "none of the above" in joined:
            errors.append(f"{path}: options: all/none of the above is prohibited")
        for key, text in texts.items():
            if exam != "fixtures" and set(re.findall(r"\b[\w'-]+\b", text)) & ABSOLUTES:
                errors.append(f"{path}: options.{key}: contains flagged absolute wording")
        largest = max(lengths.values(), default=0)
        unique_largest = list(lengths.values()).count(largest) == 1
        by_exam.setdefault(exam, []).append(
            (bool(lengths) and unique_largest and lengths.get(data.get("key"), -1) == largest, path)
        )
        if (
            lengths
            and min(lengths.values())
            and max(lengths.values()) > 1.8 * min(lengths.values())
        ):
            print(f"{path}: warning: longest option exceeds 1.8 times shortest", file=sys.stderr)
        explanation = flatten(data.get("explanation", []))
        words = set(re.findall(r"\b[a-z]+\b", explanation.casefold())) & PRODUCTION_WORDS
        if words:
            errors.append(f"{path}: explanation: contains production word {sorted(words)[0]}")
    for exam, values in by_exam.items():
        ratio = sum(longest for longest, _ in values) / len(values)
        if ratio > 0.30:
            errors.append(f"exams/{exam}: keys are longest in {ratio:.0%} of items (limit 30%)")
    return report(errors)


def lint_main(args: list[str]) -> int:
    if args == ["safety"]:
        return safety()
    if args == ["style"]:
        return style()
    print("usage: apcy lint safety|style", file=sys.stderr)
    return 2
