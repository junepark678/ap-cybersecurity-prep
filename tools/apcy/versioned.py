"""Validation and deterministic compilation for schema-v2 exam plans."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import tempfile
from pathlib import Path
from typing import Any

from apcy.mathtex import MathProblem, check_math_text, check_tex
from apcy.package import sha256_hex
from apcy.schemas import validator
from apcy.yamlio import LoadError, load_json

ROOT = Path(__file__).resolve().parents[2]
ASSET_KINDS = ("questions", "answers", "route-keys")
SCRIPT_PREFIX = "(function(r){r["
SCRIPT_SUFFIX = ");})(self.APCY_DATA=self.APCY_DATA||{});\n"
# ECMAScript WhiteSpace and LineTerminator, including every Unicode Zs code point.
JS_TRIM_CHARS = (
    "\u0009\u000b\u000c\u0020\u00a0\u1680\u2000\u2001\u2002\u2003\u2004"
    "\u2005\u2006\u2007\u2008\u2009\u200a\u202f\u205f\u3000\ufeff\u000a\u000d\u2028\u2029"
)
SUMMARY_FIELDS = ("id", "kind", "pretest", "subject")

Diagnostic = tuple[str, str, str]


def _shape(name: str, value: Any) -> list[Diagnostic]:
    return sorted(
        (
            "schema.invalid",
            "$"
            + "".join(
                f".{part}" if isinstance(part, str) else f"[{part}]" for part in error.absolute_path
            ),
            error.message,
        )
        for error in validator(name).iter_errors(value)
    )


def _profile(plan: dict) -> dict:
    path = (ROOT / "profiles" / plan["profile"]).with_suffix(".json")
    if not path.is_file():
        raise ValueError(f"unknown profile {plan['profile']}")
    profile = load_json(path)
    _require_valid(_shape("versioned-profile", profile))
    profile = _integer_values(profile)
    if profile["id"] != plan["profile"]:
        raise ValueError(f"profile ID disagrees with {plan['profile']}")
    return profile


def _math_fields(item: dict, item_path: str) -> list[tuple[str, MathProblem | None]]:
    """Every formula-bearing field of an item with its diagnostic path (ADR 0005 section 3)."""
    found = []
    for index, block in enumerate(item["stem"]):
        path = f"{item_path}.stem[{index}]"
        if block["type"] == "paragraph":
            found.append((f"{path}.text", check_math_text(block["text"])))
        elif block["type"] in ("math-inline", "math-display"):
            found.append((f"{path}.tex", check_tex(block["tex"])))
        elif block["type"] == "table":
            for column, cell in enumerate(block["columns"]):
                found.append((f"{path}.columns[{column}]", check_math_text(cell)))
            for row_index, row in enumerate(block["rows"]):
                for column, cell in enumerate(row):
                    found.append((f"{path}.rows[{row_index}][{column}]", check_math_text(cell)))
        elif block["type"] == "diagram":
            for node_index, node in enumerate(block["data"]["nodes"]):
                label = check_math_text(node["label"])
                found.append((f"{path}.data.nodes[{node_index}].label", label))
    for index, option in enumerate(item.get("options", [])):
        found.append((f"{item_path}.options[{index}]", check_math_text(option)))
    return found


def _math_message(problem: MathProblem) -> str:
    return f"{problem.detail} at offset {problem.at}"


def _scorable(item: dict) -> bool:
    return item["kind"] in {"choice", "numeric"} and not item.get("pretest", False)


def validate_plan(plan: Any) -> list[Diagnostic]:
    """Return stable (code, path, message) diagnostics; an empty list means valid."""
    errors = _shape("versioned-plan", plan)
    if errors:
        return errors
    try:
        profile = _profile(plan)
    except (ValueError, LoadError) as error:
        return [("profile.invalid", "profile", str(error))]
    return _validate_semantics(plan, profile)


def _validate_semantics(plan: dict, profile: dict) -> list[Diagnostic]:
    errors = []

    def report(code: str, path: str, message: str) -> None:
        errors.append((code, path, message))

    modules = {module["id"]: module for module in plan["modules"]}
    if len(modules) != len(plan["modules"]):
        report("module.duplicate-id", "modules", "module IDs must be unique")
    if re.fullmatch(r"exam-[0-9]+", plan["form"]):
        report("form.reserved", "form", "exam-N IDs are reserved for legacy packages")
    if sum(len(module["items"]) for module in plan["modules"]) > profile["max_form_items"]:
        report("profile.form-size", "modules", "form exceeds profile item limit")

    positions: dict[str, int] = {}
    alternatives = set()
    for index, slot in enumerate(plan["slots"]):
        names = []
        if slot["type"] == "module":
            names = [slot["module"]]
        elif slot["type"] == "route":
            names = [slot["lower"], slot["upper"]]
            alternatives.update(names)
        for name in names:
            if name not in modules:
                report("module.unknown", f"slots[{index}]", f"unknown module {name}")
            if name in positions:
                report("module.duplicate", f"modules.{name}", "module must be used exactly once")
            positions[name] = index

    seen_items = set()
    for mid, module in modules.items():
        path = f"modules.{mid}"
        if mid not in positions:
            report("module.orphan", path, "module must be used exactly once")
        for included in module["includes"]:
            if (
                included not in modules
                or included in alternatives
                or positions.get(included, len(plan["slots"])) >= positions.get(mid, -1)
            ):
                report(
                    "module.includes",
                    f"{path}.includes",
                    f"includes must name an earlier fixed module: {included}",
                )
        for index, line in enumerate(module["directions"]):
            problem = check_math_text(line)
            if problem is not None:
                report(problem.code, f"{path}.directions[{index}]", _math_message(problem))
        tools = module["tools"]
        policies = {
            "review": module["review"],
            "calculator": tools["calculator"]["mode"],
            "onEnter": tools["calculator"]["onEnter"],
            "reference": tools["reference"],
        }
        for field, value in policies.items():
            if value not in profile["policies"][field]:
                report(
                    "profile.policy", f"{path}.{field}", "policy is not permitted by the profile"
                )
        for item in module["items"]:
            iid = item["id"]
            item_path = f"{path}.items.{iid}"
            if not re.fullmatch(rf"{plan['form']}-{mid}-q[0-9]{{2,3}}", iid):
                report("item.id", item_path, "item ID must be <form>-<module>-qNN")
            if iid in seen_items:
                report("item.duplicate", item_path, "item used more than once")
            seen_items.add(iid)
            if item["kind"] == "choice" and len(item.get("options", [])) != profile["option_count"]:
                report("profile.option-count", item_path, "option count differs from profile")
            if "subject" in item and item["subject"] not in profile["subjects"]:
                report("profile.subject", item_path, "subject is not defined by the profile")
            for field, problem in _math_fields(item, item_path):
                if problem is not None:
                    report(problem.code, field, _math_message(problem))
            for index, block in enumerate(item["stem"]):
                if block["type"] != "diagram":
                    continue
                diagram_path = f"{item_path}.stem[{index}].data"
                nodes = block["data"]["nodes"]
                node_ids = {node["id"] for node in nodes}
                if len(node_ids) != len(nodes):
                    report(
                        "diagram.duplicate-node", f"{diagram_path}.nodes", "node IDs must be unique"
                    )
                for edge_index, edge in enumerate(block["data"]["edges"]):
                    for endpoint in ("from", "to"):
                        if edge[endpoint] not in node_ids:
                            report(
                                "diagram.unknown-node",
                                f"{diagram_path}.edges[{edge_index}].{endpoint}",
                                f"unknown node {edge[endpoint]}",
                            )

    for index, slot in enumerate(plan["slots"]):
        if slot["type"] != "route":
            continue
        path = f"slots[{index}]"
        source = modules.get(slot["source"])
        if source is None:
            report("module.unknown", f"{path}.source", "unknown route source module")
        if index == 0 or plan["slots"][index - 1] != {"type": "module", "module": slot["source"]}:
            report(
                "route.adjacency",
                f"{path}.source",
                "route must immediately follow its source module",
            )
        if source is not None:
            if any(item["kind"] in {"typed", "paper"} for item in source["items"]):
                report(
                    "route.source-kind",
                    f"modules.{source['id']}.items",
                    "route source cannot contain typed or paper items",
                )
            scorable = sum(map(_scorable, source["items"]))
            expected_scorable = profile.get("route_scorable")
            if expected_scorable is not None and scorable != expected_scorable.get(slot["source"]):
                report(
                    "route.scorable", f"{path}.source", "source scorable count differs from profile"
                )
            if not 1 <= slot["rule"]["threshold"] <= scorable:
                report(
                    "route.threshold",
                    f"{path}.rule.threshold",
                    "threshold exceeds source scorable count or is below one",
                )
        lower, upper = modules.get(slot["lower"]), modules.get(slot["upper"])
        if lower is not None and upper is not None:
            if (lower["minutes"], len(lower["items"]), lower["tools"]) != (
                upper["minutes"],
                len(upper["items"]),
                upper["tools"],
            ):
                report(
                    "route.alternatives",
                    path,
                    "alternatives must match in minutes, item count and tools",
                )
    return sorted(set(errors))


def _require_valid(errors: list[Diagnostic]) -> None:
    if errors:
        raise ValueError("\n".join(f"{code} {path}: {message}" for code, path, message in errors))


def _integer_values(value: Any) -> Any:
    if isinstance(value, float):
        return int(value)
    if isinstance(value, list):
        return [_integer_values(item) for item in value]
    if isinstance(value, dict):
        return {key: _integer_values(item) for key, item in value.items()}
    return value


def _module_answers(source: Path, module: dict, profile: dict) -> dict:
    mid = module["id"]
    path = source / "keys" / f"{mid}.json"
    answers = load_json(path) if path.exists() else {}
    try:
        _require_valid(_shape("versioned-answers", {"items": answers}))
    except ValueError as error:
        raise ValueError(f"keys.mismatch keys.{mid}: {error}") from error
    expected = {item["id"]: item for item in module["items"]}
    if answers.keys() - expected.keys():
        raise ValueError(f"keys.mismatch keys.{mid}: answer names an unknown item")

    choice_keys = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[: profile["option_count"]]
    for iid, item in expected.items():
        answer = answers.get(iid, {})
        criteria = answer.get("scoring", {}).get("criteria", [])
        if len({criterion["id"] for criterion in criteria}) != len(criteria):
            raise ValueError(
                f"rubric.duplicate-criterion keys.{mid}.{iid}: criterion IDs must be unique"
            )
        texts = [("rationale", answer.get("rationale"))] + [
            (f"criteria.{criterion['id']}", criterion["text"]) for criterion in criteria
        ]
        for field, text in texts:
            problem = None if text is None else check_math_text(text)
            if problem is not None:
                raise ValueError(
                    f"{problem.code} keys.{mid}.{iid}.{field}: {_math_message(problem)}"
                )
        key = answer.get("key")
        if _scorable(item):
            if (
                key is None
                or (
                    item["kind"] == "choice"
                    and (not isinstance(key, str) or len(key) != 1 or key not in choice_keys)
                )
                or (
                    item["kind"] == "numeric"
                    and any(
                        not form or form != form.strip(JS_TRIM_CHARS)
                        for form in ([key] if isinstance(key, str) else key)
                    )
                )
            ):
                raise ValueError(f"keys.mismatch keys.{mid}.{iid}: missing or invalid key")
        elif key is not None:
            raise ValueError(f"keys.mismatch keys.{mid}.{iid}: item does not accept a key")
    return {"items": _integer_values(answers)}


def _package(source: Path) -> tuple[dict, dict]:
    plan = load_json(source / "plan.json")
    _require_valid(_shape("versioned-plan", plan))
    plan = _integer_values(plan)
    try:
        profile = _profile(plan)
    except (LoadError, ValueError) as error:
        raise ValueError(f"profile.invalid profile: {error}") from error
    _require_valid(_validate_semantics(plan, profile))
    rules = profile.get("route_rules")
    if rules is not None:
        routes = {slot["source"]: slot["rule"] for slot in plan["slots"] if slot["type"] == "route"}
        if routes != rules:
            raise ValueError("route.profile: plan routes must match profile rules")
    module_ids = {module["id"] for module in plan["modules"]}
    for path in sorted((source / "keys").glob("*.json")):
        if path.stem not in module_ids:
            raise ValueError(f"keys.mismatch keys.{path.stem}: unknown module")
    metadata = {**plan, "modules": []}
    assets: dict[str, dict] = {kind: {} for kind in ASSET_KINDS}
    for module in plan["modules"]:
        mid = module["id"]
        summaries = [
            {key: item[key] for key in SUMMARY_FIELDS if key in item} for item in module["items"]
        ]
        metadata["modules"].append({**module, "items": summaries})
        assets["questions"][mid] = {"items": module["items"]}
        assets["answers"][mid] = _module_answers(source, module, profile)
    for slot in plan["slots"]:
        if slot["type"] == "route":
            mid = slot["source"]
            keys = {
                iid: answer["key"]
                for iid, answer in assets["answers"][mid]["items"].items()
                if "key" in answer
            }
            assets["route-keys"][mid] = {"rule": slot["rule"], "keys": keys}
    semantic = {"plan": metadata, "profile": profile, "assets": assets}
    manifest = {
        "plan": metadata,
        "profile": profile,
        "plan_hash": sha256_hex(semantic),
        "asset_hashes": {
            kind: {mid: sha256_hex(payload) for mid, payload in modules.items()}
            for kind, modules in assets.items()
        },
    }
    return {**manifest, "manifest_hash": sha256_hex(manifest)}, assets


def _script(path: Path, key: str, kind: str, manifest: dict, payload: dict) -> None:
    plan = manifest["plan"]
    identity = "/".join(plan[field] for field in ("program", "edition", "form"))
    envelope = {
        "format": 1,
        "schema_version": 2,
        "kind": kind,
        "exam_id": identity,
        "exam_hash": manifest["plan_hash"],
        "payload": payload,
    }
    data = json.dumps(envelope, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    path.write_text(
        f"{SCRIPT_PREFIX}{json.dumps(f'{identity}/{key}')}]=JSON.parse({json.dumps(data)}{SCRIPT_SUFFIX}",
        encoding="utf-8",
    )


def _owned_output(output: Path) -> bool:
    """Only replace an empty directory or the exact script inventory of a prior package."""
    if output.is_symlink() or not output.is_dir():
        return False
    if not any(output.iterdir()):
        return True
    try:
        script = (output / "plan.js").read_text(encoding="utf-8")
        if not script.startswith(SCRIPT_PREFIX) or not script.endswith(SCRIPT_SUFFIX):
            return False
        raw = script.removesuffix(SCRIPT_SUFFIX).split("]=JSON.parse(", 1)[1]
        manifest = json.loads(json.loads(raw))["payload"]
        if _shape("versioned-manifest", manifest):
            return False
    except (OSError, IndexError, ValueError, KeyError, TypeError):
        return False
    expected = {Path("plan.js"), *(Path(kind) for kind in ASSET_KINDS)}
    for kind, modules in manifest["asset_hashes"].items():
        expected.update(Path(kind, f"{mid}.js") for mid in modules)
    found = {entry.relative_to(output): entry for entry in output.rglob("*")}
    return found.keys() == expected and all(
        not entry.is_symlink()
        and (entry.is_dir() if relative.name in ASSET_KINDS else entry.is_file())
        for relative, entry in found.items()
    )


def compile_plan(source: Path, output: Path) -> str:
    source = source.resolve()
    output = output.absolute()
    destination = output.resolve()
    if source == destination or destination in source.parents:
        raise ValueError("output cannot be the authoring directory or an ancestor")
    manifest, assets = _package(source)

    output.parent.mkdir(parents=True, exist_ok=True)
    lock = output.parent / f".{output.name}.apcy-lock"
    lock.mkdir()
    staging = None
    try:
        staging = Path(tempfile.mkdtemp(prefix=".apcy-plan-", dir=output.parent))
        new = staging / "new"
        new.mkdir()
        _script(new / "plan.js", "plan", "plan", manifest, manifest)
        for kind, modules in assets.items():
            (new / kind).mkdir()
            for mid, payload in modules.items():
                _script(new / kind / f"{mid}.js", f"{kind}/{mid}", kind, manifest, payload)
        backup = staging / "previous"
        if output.exists() or output.is_symlink():
            if not _owned_output(output):
                raise ValueError("output contains files outside a prior compiled package")
            output.rename(backup)
        try:
            new.rename(output)
        except OSError:
            if backup.exists():
                backup.rename(output)
            raise
        if backup.exists():
            shutil.rmtree(backup)
    finally:
        # Leave the backup recoverable if restoring it also failed.
        if staging is not None and not (staging / "previous").exists():
            shutil.rmtree(staging)
        lock.rmdir()
    return manifest["plan_hash"]


def compile_main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="apcy compile-plan")
    parser.add_argument("plan_dir", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        digest = compile_plan(args.plan_dir, args.output)
    except (OSError, ValueError, LoadError) as error:
        print(str(error))
        return 1
    print(digest)
    return 0
