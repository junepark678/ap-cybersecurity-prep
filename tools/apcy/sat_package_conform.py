"""Bind one compiled SAT practice form to its freeze, profile and authored records (#370)."""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Any

from apcy import sat_blueprint as B
from apcy import sat_blueprint_constants as K
from apcy import sat_items
from apcy.rulelib import Violation
from apcy.sat_conform import conform
from apcy.sat_evidence import check_evidence
from apcy.versioned import load_compiled_package, package_from_plan
from apcy.yamlio import LoadError, load_yaml


def conform_package(
    package: Path, root: Path, reviews: Path, items_root: Path
) -> tuple[list[Violation], list[str]]:
    """Check a complete package and return path proofs only when every comparison passes."""
    try:
        manifest, assets = load_compiled_package(package)
    except (OSError, LoadError, ValueError) as error:
        return [Violation("package load", str(package), str(error), "a compiled v2 package")], []

    plan = manifest["plan"]
    form = plan["form"]
    allowed = {f"sat-{number}" for number in range(1, K.FORMS + 1)}
    if (plan["program"], plan["edition"], plan["profile"]) != (K.PROGRAM, K.EDITION, "sat/1") or (
        form not in allowed
    ):
        return [Violation("package id", form, "different identity", "a sat/1 frozen form")], []

    record, problems = B.load_form(root / f"{form}.yaml")
    if problems:
        return problems, []
    problems = B.check_form(record, stem=form, spec_root=B.REPO)
    if problems:
        return problems, []
    freeze_path = reviews / form / "blueprint.yaml"
    try:
        frozen = load_yaml(freeze_path)
    except LoadError as error:
        return [Violation("package freeze", str(freeze_path), str(error), "freeze evidence")], []
    problems = check_evidence(record, frozen, str(freeze_path))
    if problems:
        return problems, []

    for module in assets["questions"].values():
        for item in module["items"]:
            if any(
                block.get("text") == f"Placeholder for {item['id']}; not a drafted question."
                for block in item["stem"]
            ):
                problems.append(
                    Violation("package placeholder", item["id"], "scaffold", "a drafted question")
                )
    items, load_problems = sat_items.load_form_items(items_root, form)
    problems += load_problems
    found, _ = conform(record, sat_items.authored(record, items), complete=True, label=form)
    problems += found
    for name, item in items.items():
        for field, expected in (("form", form), ("revision", record["blueprint_version"])):
            if item[field] != expected:
                problems.append(
                    Violation("package authored", name, f"{field} {item[field]}", str(expected))
                )
        if sat_items.rationale_text(item).strip() in ("", "Placeholder."):
            problems.append(
                Violation(
                    "package authored",
                    name,
                    "blank or placeholder rationale",
                    "a drafted rationale",
                )
            )
    if problems:
        return problems, []

    # Use the same projection and compiler that build the package, with the actual sat/1 profile.
    # This compiles the reference in memory after projecting into a private temporary directory.
    try:
        with tempfile.TemporaryDirectory(prefix="apcy-sat-conform-") as temp:
            base = sat_items.form_dir(items_root, form)
            source = sat_items.plan_source(
                record,
                items,
                base,
                Path(temp),
                complete=True,
                profile_path=B.REPO / sat_items.PROFILE_PATH,
            )
            expected, expected_assets = package_from_plan(source)
    except (OSError, LoadError, ValueError, KeyError, TypeError) as error:
        return [Violation("package authored", form, str(error), "a complete v2 projection")], []

    problems += _compare_package(manifest, assets, expected, expected_assets)
    if problems:
        return problems, []
    return _check_paths(manifest, assets, frozen["rounds"][-1])


def _compare_package(
    manifest: dict, assets: dict, expected: dict, expected_assets: dict
) -> list[Violation]:
    plan, target = manifest["plan"], expected["plan"]
    form = plan["form"]
    found: list[Violation] = []

    def check(rule: str, where: str, field: str, actual: Any, wanted: Any) -> None:
        if actual != wanted:
            found.append(
                Violation(f"package {rule}", where, f"different {field}", f"matching {field}")
            )

    def check_rule(rule: str, where: str, actual: dict, wanted: dict) -> None:
        for field in ("kind", "v", "threshold"):
            if actual[field] != wanted[field]:
                found.append(
                    Violation(rule, where, f"{field} {actual[field]}", f"{field} {wanted[field]}")
                )

    check("profile", form, "repository sat/1 profile", manifest["profile"], expected["profile"])
    check(
        "figures",
        form,
        "authored figure inventory",
        manifest.get("figures"),
        expected.get("figures"),
    )
    for index, (actual, wanted) in enumerate(zip(plan["slots"], target["slots"])):
        where = f"{form}/slots/{index + 1}"
        if actual["type"] == wanted["type"] == "route":
            check_rule("package route", where, actual["rule"], wanted["rule"])
        check(
            "plan",
            where,
            "frozen plan entry",
            {k: v for k, v in actual.items() if k != "rule"},
            {k: v for k, v in wanted.items() if k != "rule"},
        )
    check("plan", form, "plan entry count", len(plan["slots"]), len(target["slots"]))

    modules = {module["id"]: module for module in plan["modules"]}
    check(
        "order",
        form,
        "module ids and order",
        [m["id"] for m in plan["modules"]],
        [m["id"] for m in target["modules"]],
    )
    for wanted in target["modules"]:
        mid = wanted["id"]
        if mid not in modules:
            continue
        where = f"{form}/{mid}"
        actual = modules[mid]
        for field in ("minutes", "review", "includes", "tools", "directions"):
            check("policy", where, field, actual[field], wanted[field])
        for kind, actual_rows, wanted_rows in (
            ("summary", actual["items"], wanted["items"]),
            (
                "question",
                assets["questions"][mid]["items"],
                expected_assets["questions"][mid]["items"],
            ),
        ):
            check(
                "order",
                where,
                f"{kind} ids and order",
                [i["id"] for i in actual_rows],
                [i["id"] for i in wanted_rows],
            )
            rows = {row["id"]: row for row in actual_rows}
            for row in wanted_rows:
                name = row["id"]
                if name not in rows:
                    continue
                for field in sorted(row.keys() | rows[name].keys()):
                    check(kind, name, field, rows[name].get(field), row.get(field))

        answers = assets["answers"][mid]["items"]
        expected_answers = expected_assets["answers"][mid]["items"]
        check("scoring", where, "scored answer ids", answers.keys(), expected_answers.keys())
        for name in sorted(answers.keys() & expected_answers.keys()):
            for field in sorted(answers[name].keys() | expected_answers[name].keys()):
                check(
                    "answer",
                    name,
                    field,
                    answers[name].get(field),
                    expected_answers[name].get(field),
                )

    route_keys = assets["route-keys"]
    target_keys = expected_assets["route-keys"]
    check("route keys", form, "first-module asset ids", route_keys.keys(), target_keys.keys())
    for mid in sorted(route_keys.keys() & target_keys.keys()):
        where = f"{form}/{mid}"
        check_rule("package route keys", where, route_keys[mid]["rule"], target_keys[mid]["rule"])
        keys, expected_keys = route_keys[mid]["keys"], target_keys[mid]["keys"]
        check("route keys", where, "scored key ids", keys.keys(), expected_keys.keys())
        for name in sorted(keys.keys() & expected_keys.keys()):
            check("route keys", name, "authored scored key", keys[name], expected_keys[name])
    return found


def _check_paths(manifest: dict, assets: dict, frozen: dict) -> tuple[list[Violation], list[str]]:
    plan = manifest["plan"]
    modules = {module["id"]: module for module in plan["modules"]}
    route_assets = assets["route-keys"]
    for source, route in route_assets.items():
        count = len(route["keys"])
        limit = manifest["profile"]["route_scorable"][source]
        if count != limit or not 1 <= route["rule"]["threshold"] <= count:
            return [
                Violation(
                    "package router",
                    source,
                    f"{count} keys or unreachable branch",
                    f"{limit} scored keys and two reachable branches",
                )
            ], []

    paths = B.derive_paths(plan["slots"])
    if [(name, tuple(visited)) for name, visited in paths] != list(K.PATH_TABLE):
        return [
            Violation("package paths", plan["form"], "different paths", "four exclusive paths")
        ], []
    found: list[Violation] = []
    proofs: list[str] = []
    for (name, visited), row in zip(paths, frozen["paths"], strict=True):
        visible = [item for mid in visited for item in assets["questions"][mid]["items"]]
        ids = [item["id"] for item in visible]
        pretests = [item["id"] for item in visible if item.get("pretest", False)]
        scored = [item for mid in visited for item in assets["answers"][mid]["items"]]
        expected_scored = set(row["item_ids"]) - set(row["pretests"])
        minutes = sum(modules[mid]["minutes"] for mid in visited)
        if (
            ids != row["item_ids"]
            or len(set(ids)) != row["presented"]
            or pretests != row["pretests"]
            or set(scored) != expected_scored
            or len(scored) != row["scored"]
            or minutes != row["minutes"]
        ):
            found.append(
                Violation(
                    "package path",
                    f"{plan['form']}/{name}",
                    "different sitting",
                    "frozen visible and scored ids, pretests and minutes",
                )
            )
            continue
        proofs.append(
            f"path {name}: {' → '.join(visited)} ({len(ids)} questions, "
            f"{len(scored)} scored, {len(pretests)} pretest, {minutes} timed minutes)"
        )
        proofs.append(
            f"unused on {name}: {', '.join(mid for mid in modules if mid not in visited)}"
        )
    return found, proofs if not found else []
