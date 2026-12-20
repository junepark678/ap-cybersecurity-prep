"""Validation and deterministic compilation for schema-v2 exam plans."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import tempfile
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, RefResolver

ROOT = Path(__file__).resolve().parents[2]


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def _validator() -> Draft202012Validator:
    schema_dir = ROOT / "schemas"
    schemas = {}
    for path in schema_dir.glob("*.schema.json"):
        schema = json.loads(path.read_text(encoding="utf-8"))
        schemas[schema["$id"]] = schema
    schema = schemas["https://apcy.invalid/schemas/versioned-plan.schema.json"]
    resolver = RefResolver.from_schema(schema, store=schemas)
    return Draft202012Validator(schema, resolver=resolver)


def validate_plan(plan: Any) -> list[tuple[str, str, str]]:
    """Return stable (code, path, message) diagnostics; an empty list means valid."""
    errors: list[tuple[str, str, str]] = []
    if not isinstance(plan, dict):
        return [("schema.type", "$", "expected object")]
    for error in sorted(
        _validator().iter_errors(plan), key=lambda e: (list(e.absolute_path), e.message)
    ):
        path = "$" + "".join(
            f".{part}" if isinstance(part, str) else f"[{part}]" for part in error.absolute_path
        )
        errors.append(("schema.invalid", path, error.message))
    for index, slot in enumerate(plan.get("slots", [])):
        if (
            isinstance(slot, dict)
            and slot.get("type") == "route"
            and isinstance(slot.get("rule"), dict)
            and isinstance(slot["rule"].get("threshold"), int)
            and slot["rule"]["threshold"] < 1
        ):
            errors.append(
                (
                    "route.threshold",
                    f"slots[{index}].rule.threshold",
                    "threshold must be positive",
                )
            )
    if errors:
        return errors

    modules = {module["id"]: module for module in plan["modules"]}
    if len(modules) != len(plan["modules"]):
        errors.append(("module.duplicate-id", "modules", "module ids must be unique"))
    if plan["form"].startswith("exam-"):
        errors.append(("form.reserved", "form", "exam-N ids are reserved for legacy packages"))
    profile_path = ROOT / "profiles" / Path(*plan["profile"].split("/")).with_suffix(".json")
    if not profile_path.is_file():
        errors.append(("profile.unknown", "profile", f"unknown profile {plan['profile']}"))
        profile = {"option_count": 4, "max_form_items": 200}
    else:
        profile = json.loads(profile_path.read_text(encoding="utf-8"))
    form_size = sum(len(module["items"]) for module in plan["modules"])
    if form_size > profile["max_form_items"]:
        errors.append(("profile.form-size", "modules", "form exceeds profile item limit"))
    for module in plan["modules"]:
        for index, item in enumerate(module["items"]):
            if item["kind"] == "choice" and len(item.get("options", [])) != profile["option_count"]:
                errors.append(
                    (
                        "profile.option-count",
                        f"modules.{module['id']}.items[{index}].options",
                        "option count differs from profile",
                    )
                )
            if item.get("subject") is not None and item["subject"] not in profile["subjects"]:
                errors.append(
                    (
                        "profile.subject",
                        f"modules.{module['id']}.items[{index}].subject",
                        "subject is not defined by the selected profile",
                    )
                )
    uses: dict[str, int] = {}
    seen_items: set[str] = set()
    for module in plan["modules"]:
        mid = module["id"]
        for item in module["items"]:
            if not re.fullmatch(
                rf"{re.escape(plan['form'])}-{re.escape(module['id'])}-q[0-9]{{2,3}}", item["id"]
            ):
                errors.append(
                    (
                        "item.id",
                        f"modules.{module['id']}.items.{item['id']}",
                        "item id must be <form>-<module>-qNN",
                    )
                )
            if item["id"] in seen_items:
                errors.append(
                    (
                        "item.duplicate",
                        f"modules.{mid}.items.{item['id']}",
                        "item used more than once",
                    )
                )
            seen_items.add(item["id"])
    module_order = [slot["module"] for slot in plan["slots"] if slot["type"] == "module"]
    route_alts = {
        name
        for slot in plan["slots"]
        if slot["type"] == "route"
        for name in (slot["lower"], slot["upper"])
    }
    for slot in plan["slots"]:
        names = (
            [slot["module"]]
            if slot["type"] == "module"
            else ([slot["lower"], slot["upper"]] if slot["type"] == "route" else [])
        )
        for name in names:
            uses[name] = uses.get(name, 0) + 1
            if name not in modules:
                errors.append(("module.unknown", "slots", f"unknown module {name}"))
    for mid in modules:
        if uses.get(mid, 0) != 1:
            code = "module.orphan" if uses.get(mid, 0) == 0 else "module.duplicate"
            errors.append((code, f"modules.{mid}", "module must be used exactly once"))
    for slot_index, slot in enumerate(plan["slots"]):
        if slot["type"] != "route":
            continue
        if slot["source"] not in modules:
            errors.append(
                ("module.unknown", f"slots[{slot_index}].source", "unknown route source module")
            )
            continue
        if slot_index == 0 or plan["slots"][slot_index - 1] != {
            "type": "module",
            "module": slot["source"],
        }:
            errors.append(
                (
                    "route.adjacency",
                    f"slots[{slot_index}].source",
                    "route must immediately follow its source module",
                )
            )
        for branch in (slot["lower"], slot["upper"]):
            module = modules.get(branch)
            if module is None:
                continue
            scoreable = sum(
                item["kind"] not in {"typed", "paper"} and not item.get("pretest", False)
                for item in modules[slot["source"]]["items"]
            )
            if slot["rule"]["threshold"] > scoreable:
                errors.append(
                    (
                        "route.threshold",
                        f"slots[{slot_index}].rule.threshold",
                        "threshold exceeds source scorable count",
                    )
                )
            if (
                module["minutes"] != modules[slot["lower"]]["minutes"]
                or module["minutes"] != modules[slot["upper"]]["minutes"]
            ):
                errors.append(
                    ("route.alternatives", f"slots[{slot_index}]", "alternatives differ in minutes")
                )
            if len(module["items"]) != len(modules[slot["lower"]]["items"]) or len(
                module["items"]
            ) != len(modules[slot["upper"]]["items"]):
                errors.append(
                    (
                        "route.alternatives",
                        f"slots[{slot_index}]",
                        "alternatives differ in item count",
                    )
                )
            if (
                module["tools"] != modules[slot["lower"]]["tools"]
                or module["tools"] != modules[slot["upper"]]["tools"]
            ):
                errors.append(
                    ("route.alternatives", f"slots[{slot_index}]", "alternatives differ in tools")
                )
        source = modules.get(slot["source"])
        if source and any(item["kind"] in {"typed", "paper"} for item in source["items"]):
            errors.append(
                (
                    "route.source-kind",
                    f"modules.{slot['source']}.items",
                    "route source cannot contain typed or paper items",
                )
            )
        if slot["rule"]["threshold"] < 1:
            errors.append(
                (
                    "route.threshold",
                    f"slots[{slot_index}].rule.threshold",
                    "threshold must be positive",
                )
            )
    for mid, module in modules.items():
        position = module_order.index(mid) if mid in module_order else len(module_order)
        for included in module["includes"]:
            if (
                included not in modules
                or included in route_alts
                or included not in module_order
                or module_order.index(included) >= position
            ):
                errors.append(
                    (
                        "module.includes",
                        f"modules.{mid}.includes",
                        f"includes must name an earlier fixed module: {included}",
                    )
                )
    return sorted(set(errors))


def compile_plan(source: Path, output: Path) -> str:
    plan = json.loads((source / "plan.json").read_text(encoding="utf-8"))
    errors = validate_plan(plan)
    if errors:
        raise ValueError("\n".join(f"{code} {path}: {message}" for code, path, message in errors))
    module_ids = {module["id"] for module in plan["modules"]}
    keys: dict[str, Any] = {}
    for mid in module_ids:
        path = source / "keys" / f"{mid}.json"
        if path.exists():
            keys[mid] = json.loads(path.read_text(encoding="utf-8"))
        module = next(m for m in plan["modules"] if m["id"] == mid)
        scorable = [
            item
            for item in module["items"]
            if item["kind"] in {"choice", "numeric"} and not item.get("pretest", False)
        ]
        answer_map = keys.get(mid, {})
        if not isinstance(answer_map, dict):
            raise ValueError(f"keys.mismatch keys.{mid}: expected an item-to-answer object")
        if scorable:
            expected = {item["id"] for item in scorable}
            if set(answer_map) != expected:
                raise ValueError(
                    f"keys.mismatch keys.{mid}: keys must match scorable items exactly"
                )
            for item in scorable:
                answer = answer_map[item["id"]]
                valid = (
                    isinstance(answer, str) and answer in {"A", "B", "C", "D"}
                    if item["kind"] == "choice"
                    else isinstance(answer, str) and bool(answer.strip())
                )
                if not valid:
                    raise ValueError(
                        f"keys.mismatch keys.{mid}.{item['id']}: answer is invalid for item kind"
                    )
        elif answer_map:
            raise ValueError(f"keys.mismatch keys.{mid}: non-scorable module has answer keys")
    profile_path = ROOT / "profiles" / Path(*plan["profile"].split("/")).with_suffix(".json")
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    semantic = {"plan": plan, "profile": profile, "keys": keys}
    digest = hashlib.sha256(_canonical(semantic)).hexdigest()
    package = {"plan": plan, "profile": profile, "plan_hash": digest}
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=".apcy-plan-", dir=output.parent))
    try:
        (staging / "plan.json").write_bytes(
            json.dumps(package, sort_keys=True, indent=2, ensure_ascii=False).encode() + b"\n"
        )
        for module in plan["modules"]:
            mid = module["id"]
            payload = {k: v for k, v in module.items() if k != "items"}
            payload["items"] = [
                {k: v for k, v in item.items() if k not in {"key", "rationale"}}
                for item in module["items"]
            ]
            (staging / "questions").mkdir(exist_ok=True)
            (staging / "questions" / f"{mid}.json").write_bytes(
                json.dumps(payload, sort_keys=True, indent=2, ensure_ascii=False).encode() + b"\n"
            )
            if mid in keys:
                (staging / "answers").mkdir(exist_ok=True)
                answer_payload = {"keys": keys[mid]}
                (staging / "answers" / f"{mid}.json").write_bytes(
                    json.dumps(
                        answer_payload, sort_keys=True, indent=2, ensure_ascii=False
                    ).encode()
                    + b"\n"
                )
        for slot in plan["slots"]:
            if slot["type"] == "route":
                source_id = slot["source"]
                route = {"rule": slot["rule"], "keys": keys.get(source_id, {})}
                (staging / "route-keys").mkdir(exist_ok=True)
                (staging / "route-keys" / f"{source_id}.json").write_bytes(
                    json.dumps(route, sort_keys=True, indent=2, ensure_ascii=False).encode() + b"\n"
                )
        if output.exists():
            shutil.rmtree(output)
        staging.replace(output)
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    return digest


def compile_main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="apcy compile-plan")
    parser.add_argument("plan_dir", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        digest = compile_plan(args.plan_dir, args.output)
    except (OSError, ValueError, KeyError, json.JSONDecodeError) as error:
        print(str(error))
        return 1
    print(digest)
    return 0
