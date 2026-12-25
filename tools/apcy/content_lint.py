"""Registry, safety and answer-style checks for fictional exam content.

Three gates share one reading of the content files (`content_text`) and one harvest of the
artifacts they mention (`content_artifacts`):

* `apcy registry check` validates `registry/scenarios.yaml` against its schema, checks that no
  entry belongs to two namespaces, and checks that every artifact in a file belongs to that file's
  namespace;
* `apcy lint safety` rejects addresses, domains, URL hosts and organization names that could be
  real;
* `apcy lint style` rejects answer-spotting tells and broken text.
"""

from __future__ import annotations

import ipaddress
import re
import sys
import unicodedata
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from apcy.content_artifacts import (
    DNS_NAME,
    Artifact,
    IPAddress,
    IPNetwork,
    Lexicon,
    harvest,
    normalize_dns,
    normalize_name,
    normalize_org,
)
from apcy.content_text import (
    CODE,
    LOG,
    ContentFile,
    Segment,
    all_strings,
    block_segments,
    collapse,
    content_files,
    content_segments,
    load_content,
    option_segments,
    posix,
    scan_text,
    scan_words,
    visible_length,
)
from apcy.schemas import schema_errors
from apcy.study import STUDY_PATHS, guide_artifacts, guide_files
from apcy.yamlio import LoadError, load_yaml

REGISTRY = "registry/scenarios.yaml"
DENYLIST = "registry/real-orgs-denylist.txt"
ABSOLUTE_WORDS = "registry/absolute-words.txt"
PRODUCTION_WORDS = "registry/production-words.txt"
FILE_EXTENSIONS = "registry/file-extensions.txt"
TLD_EXTENSIONS = "registry/tld-extensions.txt"
COURSE_PHRASES = "registry/course-phrases.txt"

CATEGORIES = (
    "organizations",
    "sectors",
    "settings",
    "people",
    "usernames",
    "hostnames",
    "domains",
    "address_blocks",
    "file_names",
)
# A Calculus BC namespace (`bc-1` to `bc-5`) lists only what applied calculus items use: the
# settings, the objects and the named people of a form (decision log #336, 2026-12-21). A SAT
# namespace (`sat-1` to `sat-5`, #368) is the same shape: the invented places, works, data sets
# and people of the form's passages and contexts.
BC_CATEGORIES = ("settings", "objects", "people")
BC_NAMESPACES = tuple(f"bc-{number}" for number in range(1, 6))
SAT_NAMESPACES = tuple(f"sat-{number}" for number in range(1, 6))


# `trainer` covers Calculus BC and SAT Trainer text; `trainer-uN` are Cybersecurity pools.
TRAINER = "trainer"
# Trainer reading passages are ordinary prose ("an apple harvest", "a tributary of the Amazon"), so
# in `trainer` these names on the real-organization list pass. Longer forms ("amazon web services")
# and every domain still fail.
TRAINER_ORDINARY_NAMES = frozenset(
    (
        "acer adobe amazon apple azure bing chevron cisco dell discord hilton intuit meta nasa "
        "nike norton okta oracle santander siemens suse tenable tesla twitch uber workday"
    ).split()
) | {"best buy", "carbon black", "check point", "red hat", "secret service"}


# Accounts and log files that most systems have. No Trainer pool has to own them: the accounts are
# free to every `trainer-uN`, the file names to every Trainer namespace.
TRAINER_ACCOUNTS = frozenset(
    (
        "admin administrator anonymous daemon guest nobody postgres root sysadmin www-data"
    ).split()
)
TRAINER_LOG_FILES = frozenset(
    (
        "access.log audit.log auth.log error.log events.log firewall.log ids.log proxy.log "
        "secure.log security.log server.log system.log"
    ).split()
)


def categories_of(namespace: str) -> tuple[str, ...]:
    applied = (*BC_NAMESPACES, *SAT_NAMESPACES, TRAINER)
    return BC_CATEGORIES if namespace in applied else CATEGORIES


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
KEY_LONGEST_LIMIT_PERCENT = 30
LENGTH_RATIO_WARNING = (9, 5)  # longest * 5 > shortest * 9, that is, more than 1.8 times


class ConfigError(Exception):
    """A checked-in config file is missing or unreadable."""


def read_words(root: Path, relative: str) -> list[str]:
    """One entry per line; blank lines and `#` comments are ignored."""
    path = root / relative
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise ConfigError(f"{relative}: cannot read config file: {exc}") from exc
    words = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            words.append(stripped)
    return words


def _extensions(root: Path, relative: str) -> frozenset[str]:
    return frozenset(word.casefold().lstrip(".") for word in read_words(root, relative))


def load_lexicon(root: Path, registry: Registry | None) -> Lexicon:
    """The word lists the harvest reads: file extensions, those that are also real top-level
    domains, and the file names the registry lists."""
    return Lexicon(
        _extensions(root, FILE_EXTENSIONS),
        _extensions(root, TLD_EXTENSIONS),
        frozenset(registry.by_category.get("file_names", {})) if registry else frozenset(),
    )


def report(errors: list[str]) -> int:
    for error in sorted(set(errors)):
        print(error, file=sys.stderr)
    if not errors:
        print("content lint passed")
    return int(bool(errors))


def where(path: str, token: str, message: str, field_path: str) -> str:
    return f"{path}: {token}: {message} (at {field_path})"


def in_allowed_nets(address: IPAddress) -> bool:
    return any(address in network for network in ALLOWED_NETS)


def network_allowed(network: IPNetwork) -> bool:
    """The whole network, not just its first address, lies inside one allowed range."""
    return any(
        allowed.version == network.version and network.subnet_of(allowed)  # type: ignore[arg-type]
        for allowed in ALLOWED_NETS
    )


def in_reserved_domain(name: str) -> bool:
    return any(name == suffix or name.endswith("." + suffix) for suffix in ALLOWED_DOMAINS)


# -- registry --------------------------------------------------------------------------------


@dataclass
class Registry:
    """The scenario registry in lookup form."""

    path: str
    values: dict[str, dict[str, list[str]]]  # namespace -> category -> raw values
    hostnames: dict[str, str] = field(default_factory=dict)  # normalized name -> namespace
    domains: dict[str, str] = field(default_factory=dict)
    blocks: dict[str, list[ipaddress.IPv4Network | ipaddress.IPv6Network]] = field(
        default_factory=dict
    )
    by_category: dict[str, dict[str, str]] = field(default_factory=dict)  # category -> key -> ns

    @classmethod
    def build(cls, data: dict[str, Any], path: str, errors: list[str]) -> Registry:
        values = {
            namespace: {
                category: list(entries.get(category, [])) for category in categories_of(namespace)
            }
            for namespace, entries in data["namespaces"].items()
        }
        registry = cls(path, values)
        everything: dict[str, tuple[str, str]] = {}
        dns_entries: dict[str, tuple[str, str]] = {}
        networks: list[tuple[str, str, ipaddress.IPv4Network | ipaddress.IPv6Network]] = []
        for namespace, categories in values.items():
            registry.blocks[namespace] = []
            for category, entries in categories.items():
                seen: set[str] = set()
                for raw in entries:
                    where_ = f"{path}: namespaces.{namespace}.{category}"
                    key = cls._key(category, raw)
                    if category == "address_blocks":
                        network = parse_block(raw)
                        if network is None:
                            errors.append(f"{where_}: {raw}: not a valid address block")
                            continue
                        registry.blocks[namespace].append(network)
                        networks.append((namespace, raw, network))
                        key = str(network)
                    elif category in ("hostnames", "domains") and not DNS_NAME.match(key):
                        errors.append(f"{where_}: {raw}: not a valid DNS name")
                        continue
                    if key in seen:
                        errors.append(f"{where_}: {raw}: duplicate entry")
                        continue
                    seen.add(key)
                    registry.by_category.setdefault(category, {}).setdefault(key, namespace)
                    if category == "hostnames":
                        registry.hostnames.setdefault(key, namespace)
                    elif category == "domains":
                        registry.domains.setdefault(key, namespace)
                    if category in ("hostnames", "domains"):
                        dns_entries.setdefault(f"{namespace}\0{key}", (namespace, key))
                    if category != "address_blocks":
                        other = everything.get(key)
                        if other is not None and other[0] != namespace:
                            errors.append(
                                f"{path}: {raw}: appears in namespaces {other[0]} and {namespace}"
                            )
                        everything.setdefault(key, (namespace, category))
        registry._dns_conflicts(dns_entries, errors)
        for index, (first_ns, first_raw, first) in enumerate(networks):
            for second_ns, second_raw, second in networks[index + 1 :]:
                if first_ns != second_ns and first.version == second.version:
                    if first.overlaps(second):
                        errors.append(
                            f"{path}: address blocks {first_raw} ({first_ns}) and {second_raw} "
                            f"({second_ns}) overlap"
                        )
        return registry

    @staticmethod
    def _key(category: str, raw: str) -> str:
        if category in ("hostnames", "domains"):
            return normalize_dns(scan_text(raw))
        if category == "organizations":
            return normalize_org(raw)
        return normalize_name(raw)

    def _dns_conflicts(self, entries: dict[str, tuple[str, str]], errors: list[str]) -> None:
        owners: dict[str, set[str]] = {}
        for namespace, key in entries.values():
            owners.setdefault(key, set()).add(namespace)
        for key, namespaces in owners.items():
            labels = key.split(".")
            for index in range(1, len(labels)):
                parent = ".".join(labels[index:])
                for other in owners.get(parent, ()):
                    for namespace in namespaces:
                        if other != namespace:
                            errors.append(
                                f"{self.path}: {key}: lies under {parent}, which belongs to "
                                f"namespace {other}, not {namespace}"
                            )

    def address_owner(self, address: IPAddress) -> str | None:
        for namespace, networks in self.blocks.items():
            if any(address in network for network in networks):
                return namespace
        return None

    def network_owner(self, network: IPNetwork) -> str | None:
        """The namespace one of whose blocks wholly contains the network."""
        for namespace, networks in self.blocks.items():
            if any(
                block.version == network.version and network.subnet_of(block)  # type: ignore[arg-type]
                for block in networks
            ):
                return namespace
        return None

    def hostname_owner(self, name: str) -> str | None:
        """A single-label host is owned only by a registered hostname, never by a domain."""
        return self.hostnames.get(name)

    def dns_owner(self, name: str) -> str | None:
        if name in self.hostnames:
            return self.hostnames[name]
        labels = name.split(".")
        for index in range(len(labels)):
            parent = ".".join(labels[index:])
            if parent in self.domains:
                return self.domains[parent]
        return None

    def owner(self, category: str, key: str) -> str | None:
        return self.by_category.get(category, {}).get(key)

    def organization_owner(self, key: str) -> str | None:
        """Only strip known sentence openers, never arbitrary parts of a business name."""
        owner = self.owner("organizations", key)
        first, _, rest = key.partition(" ")
        if owner is None and first in {"ask", "the", "a", "an", "contact", "visit", "notify"}:
            return self.owner("organizations", rest)
        return owner


def parse_block(raw: str) -> ipaddress.IPv4Network | ipaddress.IPv6Network | None:
    try:
        return ipaddress.ip_network(raw.strip(), strict=True)
    except ValueError:
        return None


def load_registry(root: Path, errors: list[str]) -> Registry | None:
    """Read the registry, validate it against its schema, then build the lookups."""
    path = root / REGISTRY
    try:
        data = load_yaml(path)
    except LoadError as exc:
        errors.append(str(exc))
        return None
    problems = schema_errors("registry", data)
    if problems:
        errors.extend(f"{REGISTRY}: {where_}: {message}" for where_, message in problems)
        return None
    registry = Registry.build(data, REGISTRY, errors)
    return registry


CATEGORY_NAMES = {
    "address": "address",
    "network": "network",
    "dns": "domain",
    "hostname": "hostname",
    "username": "username",
    "organization": "organization",
    "file": "file name",
}


def owner_of(registry: Registry, artifact: Artifact) -> str | None:
    if artifact.kind == "address" and artifact.address is not None:
        return registry.address_owner(artifact.address)
    if artifact.kind == "network" and artifact.network is not None:
        return registry.network_owner(artifact.network)
    if artifact.kind == "hostname":
        return registry.hostname_owner(artifact.key)
    if artifact.kind == "dns":
        return registry.dns_owner(artifact.key)
    if artifact.kind == "username":
        return registry.owner("usernames", artifact.key)
    if artifact.kind == "organization":
        return registry.organization_owner(artifact.key)
    if artifact.kind == "file":
        return registry.owner("file_names", artifact.key)
    return None


@dataclass
class Leak:
    namespace: str
    category: str
    pattern: re.Pattern[str]
    code_only: bool


def leak_patterns(registry: Registry) -> list[Leak]:
    """Names owned by a namespace that must not appear anywhere in another namespace's files.

    Organizations and people are matched everywhere. A hostname or username made of plain letters
    ("backup") is also a common word, so it is matched only inside code and log text; one with a
    digit, hyphen, dot or underscore is matched everywhere.
    """
    leaks: list[Leak] = []
    for namespace, categories in registry.values.items():
        groups: dict[tuple[str, bool], list[str]] = {}
        for category in ("organizations", "people", "hostnames", "usernames"):
            for raw in categories.get(category, ()):
                key = normalize_org(raw) if category == "organizations" else normalize_name(raw)
                if len(key) < 3 or (category == "hostnames" and "." in key):
                    continue
                plain = key.isalpha() and category in ("hostnames", "usernames")
                groups.setdefault((category, plain), []).append(key)
        for (category, plain), keys in groups.items():
            body = "|".join(
                r"[\s,]+".join(re.escape(word) for word in key.split())
                for key in sorted(set(keys), key=len, reverse=True)
            )
            pattern = re.compile(rf"(?<![\w-])(?:{body})(?![\w-])", re.IGNORECASE)
            leaks.append(Leak(namespace, category, pattern, plain))
    return leaks


LEAK_NAMES = {
    "organizations": "organization",
    "people": "person",
    "hostnames": "hostname",
    "usernames": "username",
}


def scenario_content(
    root: Path, errors: list[str], study_only: Path | None = None
) -> Iterator[tuple[ContentFile, list[Segment]]]:
    """Include generated worksheets and keys, or validate just a staged study directory."""
    if study_only is None:
        for item, data in load_content(content_files(root, errors), root, errors):
            yield item, content_segments(item.kind, data)
        from apcy.trainer.check import lint_content

        yield from lint_content(root, errors)
        directories = [root / path for path in (*STUDY_PATHS, Path("study/drills/generated"))]
    else:
        directories = [study_only]
    for guides in directories:
        for path in guide_files(guides, missing_ok=study_only is None, errors=errors):
            try:
                segments = list(guide_artifacts(path))
            except (LoadError, OSError, UnicodeError, yaml.YAMLError, ValueError) as exc:
                errors.append(f"{posix(path, root)}: {exc}")
                continue
            yield ContentFile("study", guides, "guide", path), segments


def check_registry(root: Path | None = None, *, study_only: Path | None = None) -> int:
    root = root or Path(".")
    errors: list[str] = []
    registry = load_registry(root, errors)
    if registry is None:
        return report(errors)
    try:
        lexicon = load_lexicon(root, registry)
        denied = load_denylist(root)
    except ConfigError as exc:
        errors.append(str(exc))
        return report(errors)
    for namespace, categories in registry.values.items():
        for category, entries in categories.items():
            for raw in entries:
                hit = denied.search(scan_text(raw))
                if hit:
                    errors.append(
                        f"{REGISTRY}: namespaces.{namespace}.{category}: {raw}: "
                        f"organization is on the real-org denylist ({hit})"
                    )
    leaks = leak_patterns(registry)
    for item, segments in scenario_content(root, errors, study_only):
        relative = posix(item.path, root)
        if item.namespace not in registry.values:
            errors.append(f"{relative}: no namespace {item.namespace} in {REGISTRY}")
            continue
        errors.extend(
            segment_ownership(registry, item.namespace, segments, relative, lexicon, leaks)
        )
    return report(errors)


def segment_ownership(
    registry: Registry,
    namespace: str,
    segments: list[Segment],
    relative: str,
    lexicon: Lexicon,
    leaks: list[Leak],
) -> list[str]:
    """Artifacts not registered in this namespace, and names another namespace owns."""
    errors: list[str] = []
    for segment in segments:
        for artifact in harvest(
            segment.text, segment.ctx, lexicon, segment.file_field, segment.inline_code
        ):
            errors.extend(ownership_errors(registry, namespace, artifact, relative, segment))
        text = scan_text(segment.text)
        for leak in leaks:
            if leak.namespace == namespace:
                continue
            regions = ((0, len(text)),)
            if leak.code_only and segment.ctx not in (CODE, LOG):
                regions = segment.inline_code
            for match in (
                hit for left, right in regions for hit in leak.pattern.finditer(text[left:right])
            ):
                # A first name alone is anyone's ("Clara", "Aloe vera"); a full name is not.
                lone = leak.category == "people" and len(match.group(0).split()) == 1
                if namespace == TRAINER and lone:
                    continue
                if leak.category == "usernames" and _free_account(namespace, match.group(0)):
                    continue
                errors.append(
                    where(
                        relative,
                        match.group(0),
                        f"{LEAK_NAMES[leak.category]} belongs to namespace "
                        f"{leak.namespace}, not {namespace}",
                        segment.field,
                    )
                )
    return errors


def _free_account(namespace: str, name: str) -> bool:
    return namespace.startswith(f"{TRAINER}-u") and name.casefold() in TRAINER_ACCOUNTS


def ownership_errors(
    registry: Registry, namespace: str, artifact: Artifact, relative: str, segment: Segment
) -> list[str]:
    if artifact.kind == "invalid":
        return [where(relative, artifact.token, "malformed address or host", segment.field)]
    if artifact.kind == "username" and _free_account(namespace, artifact.key):
        return []
    log = artifact.kind == "file" and artifact.key.casefold() in TRAINER_LOG_FILES
    if log and namespace.startswith(TRAINER):
        return []
    owner = owner_of(registry, artifact)
    name = CATEGORY_NAMES[artifact.kind]
    if artifact.kind == "file":
        if owner is None or owner == namespace:
            return []
    elif owner == namespace:
        return []
    if owner is None and artifact.kind == "network":
        message = (
            f"{name} is not registered in {namespace}: it must lie wholly inside one registered "
            f"address block"
        )
    elif owner is None:
        message = f"{name} is not registered in {namespace}"
    else:
        message = f"{name} belongs to namespace {owner}, not {namespace}"
    return [where(relative, artifact.token, message, segment.field)]


# -- safety ----------------------------------------------------------------------------------


class Denylist:
    """Real organization, agency and product names, matched inside prose."""

    def __init__(self, names: list[str], course_phrases: list[str] | None = None) -> None:
        self.pattern, self.count = self._compile(names)
        self.course = self._compile(course_phrases)[0] if course_phrases else None

    @staticmethod
    def _compile(names: list[str]) -> tuple[re.Pattern[str], int]:
        parts = []
        for name in sorted({scan_text(name).casefold() for name in names}, key=len, reverse=True):
            words = [re.escape(word) for word in re.split(r"[\s-]+", name) if word]
            if words:
                parts.append(r"[\s-]+".join(words))
        pattern = re.compile(rf"(?<!\w)(?:{'|'.join(parts) or '(?!)'})(?!\w)", re.IGNORECASE)
        return pattern, len(parts)

    def _cleared(self, text: str) -> str:
        """The text with the course phrases blanked out: `padding oracle` is a cryptographic term
        and not the company, while `Oracle` on its own is still the company."""
        if self.course is None:
            return text
        return self.course.sub(lambda match: " " * len(match.group(0)), text)

    def search(self, text: str) -> str | None:
        match = self.pattern.search(self._cleared(text))
        return match.group(0) if match else None

    def findall(self, text: str) -> list[str]:
        return [match.group(0) for match in self.pattern.finditer(self._cleared(text))]


def load_denylist(root: Path, namespace: str = "") -> Denylist:
    names = read_words(root, DENYLIST)
    if namespace == TRAINER:
        names = [name for name in names if name.casefold() not in TRAINER_ORDINARY_NAMES]
    return Denylist(names, read_words(root, COURSE_PHRASES))


def safety_errors(artifact: Artifact, relative: str, segment: Segment) -> list[str]:
    if artifact.kind == "invalid":
        return [where(relative, artifact.token, "malformed address or host", segment.field)]
    if artifact.kind == "address" and artifact.address is not None:
        if not in_allowed_nets(artifact.address):
            return [
                where(relative, artifact.token, "address is outside reserved ranges", segment.field)
            ]
    elif artifact.kind == "network" and artifact.network is not None:
        if not network_allowed(artifact.network):
            return [
                where(
                    relative,
                    artifact.token,
                    "network is not wholly inside the reserved ranges",
                    segment.field,
                )
            ]
    elif artifact.kind == "dns" or (artifact.kind == "hostname" and artifact.url):
        if not in_reserved_domain(artifact.key):
            return [
                where(relative, artifact.token, "domain is outside reserved domains", segment.field)
            ]
    return []


def safety(root: Path | None = None, *, study_only: Path | None = None) -> int:
    root = root or Path(".")
    errors: list[str] = []
    registry_errors: list[str] = []
    registry = load_registry(root, registry_errors)
    try:
        lexicon = load_lexicon(root, registry)
        denied = load_denylist(root)
        trainer_denied = load_denylist(root, TRAINER)
    except ConfigError as exc:
        return report([str(exc)])
    for item, segments in scenario_content(root, errors, study_only):
        relative = posix(item.path, root)
        names = trainer_denied if item.namespace == TRAINER else denied
        errors.extend(segment_safety(segments, relative, lexicon, names))
    return report(errors)


def segment_safety(
    segments: list[Segment], relative: str, lexicon: Lexicon, denied: Denylist
) -> list[str]:
    """Addresses, domains and organization names that could be real."""
    errors: list[str] = []
    for segment in segments:
        for artifact in harvest(
            segment.text, segment.ctx, lexicon, segment.file_field, segment.inline_code
        ):
            errors.extend(safety_errors(artifact, relative, segment))
        for name in denied.findall(scan_text(segment.text)):
            errors.append(
                where(relative, name, "organization is on the real-org denylist", segment.field)
            )
    return errors


# -- style -----------------------------------------------------------------------------------

CP1252_SPECIALS = "€‚ƒ„…†‡ˆ‰Š‹ŒŽ‘’“”•–—˜™š›œžŸ"
MOJIBAKE_LEAD = re.compile(f"[Â-ô][\u0080-¿{CP1252_SPECIALS}]{{1,3}}")
NONCHARACTERS = {chr(code) for code in range(0xFDD0, 0xFDF0)} | {
    chr(plane * 0x10000 + low) for plane in range(17) for low in (0xFFFE, 0xFFFF)
}
ABOVE = re.compile(r"\b(?:all|none) of the above\b")
WORD = re.compile(r"[^\W_]+(?:['’][^\W_]+)*")


def mojibake(text: str) -> str | None:
    """UTF-8 text that was decoded as Windows-1252 or Latin-1 and so shows sequences like Ã©."""
    for match in MOJIBAKE_LEAD.finditer(text):
        run = match.group(0)
        for size in range(2, len(run) + 1):
            for codec in ("cp1252", "latin-1"):
                try:
                    fixed = run[:size].encode(codec).decode("utf-8")
                except (UnicodeEncodeError, UnicodeDecodeError):
                    continue
                if len(fixed) == 1:
                    return run[:size]
    return None


def broken_text(text: str) -> list[str]:
    """Descriptions of the characters that must not appear in exam text."""
    found: list[str] = []
    for char in dict.fromkeys(text):
        category = unicodedata.category(char)
        if char == "�":
            found.append("U+FFFD replacement character")
        elif category == "Co":
            found.append(f"private-use character U+{ord(char):04X}")
        elif category == "Cc" and char not in "\n\r\t":
            found.append(f"control character U+{ord(char):04X}")
        elif char in NONCHARACTERS:
            found.append(f"noncharacter U+{ord(char):04X}")
    sequence = mojibake(text)
    if sequence:
        found.append(f"mojibake sequence {sequence!r}")
    return found


def style(root: Path | None = None) -> int:
    root = root or Path(".")
    errors: list[str] = []
    try:
        absolutes = {word.casefold() for word in read_words(root, ABSOLUTE_WORDS)}
        production = {word.casefold() for word in read_words(root, PRODUCTION_WORDS)}
    except ConfigError as exc:
        return report([str(exc)])
    longest_keys: dict[Path, list[bool]] = {}
    for item, data in load_content(content_files(root, errors), root, errors):
        relative = posix(item.path, root)
        for field_path, text in all_strings(data):
            for problem in broken_text(text):
                errors.append(f"{relative}: {field_path}: text contains {problem}")
        # Inline runs are separate strings above; a reader sees them as one text, so a UTF-8
        # sequence split across runs (["Ã", {"em": "©"}]) is read on the rendered text too.
        for segment in content_segments(item.kind, data):
            sequence = mojibake(segment.text)
            if sequence:
                errors.append(
                    f"{relative}: {segment.field}: text contains mojibake sequence {sequence!r}"
                )
        if item.kind == "item" and isinstance(data, dict):
            check_item(data, item.exam_dir, relative, absolutes, production, errors, longest_keys)
    from apcy.trainer.check import style_errors

    errors.extend(style_errors(root))
    for exam_dir, flags in sorted(longest_keys.items()):
        if sum(flags) * 100 > len(flags) * KEY_LONGEST_LIMIT_PERCENT:
            errors.append(
                f"{posix(exam_dir, root)}: keys are longest in {sum(flags) / len(flags):.0%} of "
                f"items (limit {KEY_LONGEST_LIMIT_PERCENT}%)"
            )
    return report(errors)


def check_item(
    data: dict[str, Any],
    exam_dir: Path,
    relative: str,
    absolutes: set[str],
    production: set[str],
    errors: list[str],
    longest_keys: dict[Path, list[bool]],
) -> None:
    options = option_segments(data)
    lengths = {key: visible_length(segments) for key, segments in options.items()}
    for key, segments in options.items():
        text = scan_words(segments).casefold()
        if ABOVE.search(collapse(text)):
            errors.append(f"{relative}: options.{key}: all/none of the above is prohibited")
        flagged = sorted({word for word in WORD.findall(text) if word in absolutes})
        for word in flagged:
            errors.append(f"{relative}: options.{key}: contains flagged absolute word {word!r}")
    key = data.get("key")
    longest = max(lengths.values(), default=0)
    unique_longest = list(lengths.values()).count(longest) == 1
    longest_keys.setdefault(exam_dir, []).append(
        bool(lengths) and unique_longest and lengths.get(key) == longest
    )
    shortest = min(lengths.values(), default=0)
    if shortest and longest * LENGTH_RATIO_WARNING[1] > shortest * LENGTH_RATIO_WARNING[0]:
        print(
            f"{relative}: warning: longest option ({longest} characters) exceeds 1.8 times "
            f"the shortest ({shortest})",
            file=sys.stderr,
        )
    explanation = scan_words(list(block_segments(data.get("explanation"), "explanation")))
    for word in sorted({word for word in WORD.findall(explanation.casefold())} & production):
        errors.append(f"{relative}: explanation: contains production word {word!r}")


def lint_main(args: list[str], root: Path | None = None) -> int:
    if args == ["safety"]:
        return safety(root)
    if args == ["style"]:
        return style(root)
    print("usage: apcy lint safety|style", file=sys.stderr)
    return 2
