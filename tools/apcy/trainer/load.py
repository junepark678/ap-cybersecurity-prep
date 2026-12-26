"""Read the Trainer bank: authored skill directories, the topic drills and template variants.

Loading never judges content. A file that cannot be read is reported and its skill is left empty;
`apcy.trainer.check` does everything else.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

from apcy import yamlio
from apcy.trainer import drill_import, templates
from apcy.yamlio import LoadError, load_json, load_yaml

CONTENT = Path("trainer/content")
SKILLS = Path("trainer/skills.json")
WITHDRAWN = Path("trainer/withdrawn.yaml")
# Why a question was withdrawn. `mock`: the question gave away a mock question.
REASONS = ("wrong-key", "unclear", "out-of-scope", "mock")
SKILL_FILES = ("items.yaml", "sheet.yaml", "review.yaml", "lock.json")
TEMPLATE_KEY = re.compile(r"-(t\d{1,2})[emh]-\d{3}$")  # in a variant's id


class _Fast(yaml.CSafeLoader):
    """The strict loader of `apcy.yamlio` on libyaml: the whole bank is read on every check."""


_Fast.yaml_implicit_resolvers = yamlio.StrictLoader.yaml_implicit_resolvers
_Fast.add_constructor("tag:yaml.org,2002:int", yamlio._construct_int)
_Fast.add_constructor("tag:yaml.org,2002:bool", yamlio._construct_bool)
_Fast.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, yamlio._construct_mapping)


def read_yaml(path: Path) -> Any:
    try:
        return yaml.load(path.read_text(encoding="utf-8"), Loader=_Fast)
    except (OSError, UnicodeDecodeError, yaml.YAMLError, ValueError, RecursionError):
        return load_yaml(path)  # the strict loader names the file and line


@dataclass
class Report:
    """Every problem found, in the order found. `warnings` never fail a run."""

    problems: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def add(
        self, path: str, message: str, item: str | None = None, line: int | None = None
    ) -> None:
        where = f"{path}:{line}" if line else path
        self.problems.append(f"{where}: {item}: {message}" if item else f"{where}: {message}")


@dataclass
class Item:
    data: dict[str, Any]  # the trainer item shape, without `skill`
    origin: str  # "authored", "drill" or "template"
    path: str
    line: int | None = None
    template_author: str = ""  # who wrote a variant's template; a ported one names only its drill
    withdrawn: bool = False  # this revision is in withdrawn.yaml: no pack, count or solve holds it

    @property
    def id(self) -> str:
        return str(self.data.get("id"))


@dataclass
class Skill:
    row: dict[str, Any]  # its row in trainer/skills.json
    directory: Path
    path: str  # the directory relative to the root, for messages
    items: list[Item] = field(default_factory=list)
    document: Any = None  # items.yaml as read
    sheet: Any = None
    review: Any = None
    lock: dict[str, Any] | None = None
    broken: set[str] = field(default_factory=set)  # template keys that failed and gave nothing

    @property
    def id(self) -> str:
        return self.row["id"]

    @property
    def program(self) -> str:
        return self.row["program"]

    def of(self, origin: str) -> list[Item]:
        return [item for item in self.items if item.origin == origin]


@dataclass
class Bank:
    root: Path
    skills: dict[str, Skill]  # every skill of skills.json, in its order, with or without content
    withdrawn: list[dict[str, Any]] = field(default_factory=list)

    def withdrawal(self, item_id: str, rev: int) -> dict[str, Any] | None:
        """The row that withdraws this revision of this item, if any."""
        for row in self.withdrawn:
            if row["id"] == item_id and (row["revs"] == "all" or rev in row["revs"]):
                return row
        return None


def item_line(text: str, item_id: str) -> int | None:
    # The id leads the pattern, so the search can skip to it: a look back first would be tried
    # at every character of the file, once for each item.
    name = re.escape(item_id)
    match = re.search(rf"{name}(?<![\w-]{name})(?![\w-])", text)
    return text.count("\n", 0, match.start()) + 1 if match else None


def _shown(root: Path, path: Path) -> str:
    return (path.relative_to(root) if path.is_relative_to(root) else path).as_posix()


def _withdrawn(path: Path, shown: str, report: Report) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    try:
        data = read_yaml(path)
    except LoadError as error:
        report.problems.append(str(error))
        return []
    rows = data.get("withdrawn") if isinstance(data, dict) else None
    good = []
    for number, row in enumerate(rows if isinstance(rows, list) else [None]):
        if (
            isinstance(row, dict)
            and set(row) == {"id", "revs", "reason", "void"}
            and isinstance(row["id"], str)
            and (row["revs"] == "all" or isinstance(row["revs"], list))
            and row["reason"] in REASONS
            and isinstance(row["void"], bool)
        ):
            good.append(row)
        else:
            report.add(
                shown,
                f"withdrawn[{number}]: expected {{id, revs: all | [1], reason: "
                f"{' | '.join(REASONS)}, void: true | false}}",
            )
    return good


def _read_skill(root: Path, skill: Skill, report: Report) -> None:
    for entry in sorted(skill.directory.iterdir()):
        if entry.name == "figures" and entry.is_dir():
            continue
        if entry.name not in SKILL_FILES or not entry.is_file() or entry.is_symlink():
            report.add(f"{skill.path}/{entry.name}", "unexpected file in a skill directory")
    for name, attribute in (
        ("items.yaml", "document"),
        ("sheet.yaml", "sheet"),
        ("review.yaml", "review"),
        ("lock.json", "lock"),
    ):
        path = skill.directory / name
        if not path.is_file():
            continue
        try:
            value = load_json(path) if name.endswith(".json") else read_yaml(path)
        except LoadError as error:
            report.problems.append(str(error))
            continue
        setattr(skill, attribute, value)


def _authored(skill: Skill) -> list[Item]:
    document = skill.document
    items = document.get("items") if isinstance(document, dict) else None
    if not isinstance(items, list):
        return []
    path = f"{skill.path}/items.yaml"
    text = (skill.directory / "items.yaml").read_text(encoding="utf-8")
    return [
        Item(data, "authored", path, item_line(text, str(data.get("id"))))
        for data in items
        if isinstance(data, dict)
    ]


def _variants(skill: Skill, only: frozenset[str] | None) -> list[Item]:
    if only is not None and skill.id not in only:
        return []
    rows = templates.variants(skill.id, only)
    authors = templates.authors(skill.id, only) if rows else {}
    items = []
    for data in rows:
        key = TEMPLATE_KEY.search(str(data.get("id")))
        author = authors.get(key[1], "") if key else ""
        items.append(Item(data, "template", skill.path, template_author=author))
    return items


def _template_failures(
    skills: dict[str, Skill], only: frozenset[str] | None, report: Report
) -> None:
    for failure in templates.failures(only):
        skill = skills.get(failure.skill)
        if skill is None:  # a module that could not be read names its file, not a skill
            report.add("tools/apcy/trainer/templates", f"template {failure}")
        else:
            skill.broken.add(failure.template)
            report.add(skill.path, f"template {failure}")


def select(bank: Bank, targets: list[str], report: Report) -> list[Skill]:
    """Skills named by id or by a directory at or above their own; all of them without targets."""
    if not targets:
        return list(bank.skills.values())
    chosen: dict[str, Skill] = {}
    for target in targets:
        if target in bank.skills:
            chosen[target] = bank.skills[target]
            continue
        directory = Path(target).resolve()
        found = [
            skill
            for skill in bank.skills.values()
            if skill.directory.resolve().is_relative_to(directory) and skill.directory.is_dir()
        ]
        if not found:
            report.add(target, "not a skill id or a directory with skill content")
        chosen.update((skill.id, skill) for skill in found)
    return list(chosen.values())


def load(
    root: Path, source: Path | None = None, targets: list[str] | None = None
) -> tuple[Bank, Report]:
    """The whole bank under `root`, and the problems met while reading it.

    `source` names another tree of authored content laid out like trainer/ (`content/` and
    `withdrawn.yaml`), such as a test fixture. It is read alone, without the drills or the
    template engine.

    `targets` are the skills a command was asked for, as `select` takes them. The templates of no
    other skill are built, and what is wrong with another skill is only counted, in a warning.
    """
    report = Report()
    content = source / "content" if source else root / CONTENT
    withdrawn = source / WITHDRAWN.name if source else root / WITHDRAWN
    skills = {}
    for row in load_json(root / SKILLS)["skills"]:
        directory = content / row["program"] / row["id"]
        skills[row["id"]] = Skill(row, directory, _shown(root, directory))
    only = None
    if targets:
        only = frozenset(skill.id for skill in select(Bank(root, skills), targets, Report()))
    for program in sorted(content.iterdir()) if content.is_dir() else []:
        for directory in sorted(program.iterdir()) if program.is_dir() else [program]:
            skill = skills.get(directory.name)
            if skill is None or directory != skill.directory or not directory.is_dir():
                report.add(
                    _shown(root, directory),
                    "unknown skill: expected <program>/<skill> from trainer/skills.json",
                )
            else:
                _read_skill(root, skill, report)
    bank = Bank(root, skills, _withdrawn(withdrawn, _shown(root, withdrawn), report))
    drills = {} if source else drill_import.drill_items(root, report)
    if not source:
        _template_failures(skills, only, report)
    for skill in skills.values():
        skill.items = [
            *drill_import.with_revs(drills.get(skill.id, []), skill.lock),
            *_authored(skill),
            *([] if source else _variants(skill, only)),
        ]
        for item in skill.items:
            item.withdrawn = bank.withdrawal(item.id, item.data.get("rev")) is not None
    if only is not None:
        others = tuple(
            f"{name}{end}"
            for skill in skills.values()
            if skill.id not in only
            for name in (skill.path, skill.directory.as_posix())
            for end in "/:"
        )
        found = len(report.problems)
        report.problems = [line for line in report.problems if not line.startswith(others)]
        if hidden := found - len(report.problems):
            report.warnings.append(
                f"{hidden} problem{'s' if hidden > 1 else ''} in other skills not shown; "
                "`uv run apcy trainer check` lists them"
            )
    return bank, report
