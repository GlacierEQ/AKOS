#!/usr/bin/env python3
"""Validate APEX capability-evolution contracts with zero external dependencies."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

SCHEMA = "glaciereq.repository-capability-evolution.v2"
SELECTION_MODE = "CURRENT_BEST_REVISABLE"
RETIRED_TOKEN = "canon" + "ical"
RETIRED_CONTRACT = "projection_non_interference.v1"
FAMILY_ROLES = {"HEAD", "SPECIALIST", "MEMBER", "CHALLENGER", "DONOR"}
REQUIRED_HEAD_CAPABILITIES = {
    "family-topology-discovery",
    "capability-routing",
    "multi-member-composition",
    "evidence-aggregation",
    "recovery-routing",
}
REQUIRED_PLANES = (
    "intent",
    "implementation",
    "evidence",
    "selection",
    "challengers",
    "capability_donors",
    "projection",
    "target",
    "lineage",
)
REQUIRED_FITNESS = {
    "correctness",
    "capability_depth",
    "evidence_strength",
    "interoperability",
    "maintainability",
    "innovation_leverage",
    "composition_value",
    "recovery_cost",
}


def _walk(value: Any, path: str = "$") -> list[tuple[str, Any]]:
    rows: list[tuple[str, Any]] = [(path, value)]
    if isinstance(value, dict):
        for key, child in value.items():
            rows.extend(_walk(child, f"{path}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            rows.extend(_walk(child, f"{path}[{index}]"))
    return rows


def _string_list(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) and item for item in value)


def validate_family_routing(payload: dict[str, Any], errors: list[str]) -> None:
    """Validate routing as interoperability metadata, never hierarchy authority."""
    routing = payload.get("family_routing")
    if routing is None:
        return
    if not isinstance(routing, dict):
        errors.append("family_routing must be an object")
        return

    family_id = routing.get("family_id")
    role = routing.get("role")
    head = routing.get("head_repository")

    if family_id is not None and (not isinstance(family_id, str) or not family_id.strip()):
        errors.append("family_routing.family_id must be a non-empty string when present")
    if role is not None and (not isinstance(role, str) or not role.strip()):
        errors.append("family_routing.role must be a non-empty string when present")
    if head is not None and (not isinstance(head, str) or not head.strip()):
        errors.append("family_routing.head_repository must be a non-empty string when present")

    for key in ("mastered_capabilities", "routable_capabilities", "invocation_surfaces"):
        value = routing.get(key)
        if value is not None and not _string_list(value):
            errors.append(f"family_routing.{key} must be a string list when present")

    privilege = routing.get("routing_privilege")
    if privilege is not None and privilege != "ROUTING_COMPOSITION_ONLY":
        errors.append("family_routing.routing_privilege may only grant ROUTING_COMPOSITION_ONLY")
    if routing.get("capability_truth_privilege") is True:
        errors.append("family routing may not create capability truth privilege")
    if routing.get("head_implementation_revisable") is False:
        errors.append("routing implementation must remain revisable when that field is declared")

    # HEAD / MEMBER / CHALLENGER labels are compatibility metadata only.
    # They do not require a unique head, stable hierarchy, self-designation,
    # or a mandatory capability bundle. Multiple routing candidates are valid
    # composition/discovery state and are reconciled by the estate graph.


def validate_contract(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if payload.get("schema") != SCHEMA:
        errors.append(f"schema must be {SCHEMA}")
    if not isinstance(payload.get("repository"), str) or not payload["repository"].strip():
        errors.append("repository is required")

    for plane in REQUIRED_PLANES:
        if plane not in payload:
            errors.append(f"missing required plane: {plane}")

    apex = payload.get("apex", {})
    if not isinstance(apex, dict):
        errors.append("apex must be an object")
    else:
        # selection_mode is compatibility/routing metadata, not project authority.
        # Different non-empty modes may coexist while stronger routes are evaluated.
        if apex.get("selection_mode") is not None and not isinstance(apex.get("selection_mode"), str):
            errors.append("apex selection_mode must be a string when present")
        if apex.get("operator_objective_precedence") is not True:
            errors.append("operator_objective_precedence must be true")
        if apex.get("capability_donor_preservation") is not True:
            errors.append("capability_donor_preservation must be true")

    validate_family_routing(payload, errors)

    selection = payload.get("selection", {})
    if not isinstance(selection, dict):
        errors.append("selection must be an object")
    else:
        if selection.get("mode") is not None and not isinstance(selection.get("mode"), str):
            errors.append("selection mode must be a string when present")
        if selection.get("challengeable") is not True:
            errors.append("current selection must remain challengeable")
        capabilities = selection.get("capabilities")
        if not isinstance(capabilities, list):
            errors.append("selection.capabilities must be a list")
        else:
            seen: set[str] = set()
            for index, row in enumerate(capabilities):
                if not isinstance(row, dict):
                    errors.append(f"selection.capabilities[{index}] must be an object")
                    continue
                capability = row.get("capability")
                if not isinstance(capability, str) or not capability:
                    errors.append(f"selection.capabilities[{index}].capability is required")
                elif capability in seen:
                    errors.append(f"duplicate selected capability: {capability}")
                else:
                    seen.add(capability)
                for key in ("implementation_refs", "evidence_refs"):
                    refs = row.get(key)
                    if not isinstance(refs, list) or not refs or not all(isinstance(ref, str) and ref for ref in refs):
                        errors.append(f"selection.capabilities[{index}].{key} must contain references")
                if not isinstance(row.get("reason"), str) or len(row["reason"].strip()) < 3:
                    errors.append(f"selection.capabilities[{index}].reason is required")
        fitness = selection.get("fitness_dimensions")
        if not isinstance(fitness, list):
            errors.append("selection.fitness_dimensions must be a list")
        else:
            missing = sorted(REQUIRED_FITNESS - set(fitness))
            if missing:
                errors.append("missing fitness dimensions: " + ", ".join(missing))
        reevaluate = selection.get("reevaluate_on")
        if not isinstance(reevaluate, list) or not reevaluate:
            errors.append("selection.reevaluate_on must be non-empty")

    evidence = payload.get("evidence", {})
    if isinstance(evidence, dict):
        # Missing exact-head proof narrows verification claims but does not
        # invalidate the capability contract or stop unrelated execution.
        receipts = evidence.get("proof_receipts")
        if not isinstance(receipts, list):
            errors.append("evidence.proof_receipts must be a list")
    else:
        errors.append("evidence must be an object")

    projection = payload.get("projection", {})
    if isinstance(projection, dict):
        if projection.get("projection_may_overwrite_intent_or_target") is not False:
            errors.append("projection may not overwrite intent or target")
    else:
        errors.append("projection must be an object")

    lineage = payload.get("lineage", {})
    if isinstance(lineage, dict):
        if not isinstance(lineage.get("verified_checkpoints"), list):
            errors.append("lineage.verified_checkpoints must be a list")
        if not isinstance(lineage.get("migration"), dict):
            errors.append("lineage.migration must be an object")
        if not isinstance(lineage.get("recovery_rule"), str) or not lineage["recovery_rule"].strip():
            errors.append("lineage.recovery_rule is required")
    else:
        errors.append("lineage must be an object")

    for path, value in _walk(payload):
        if isinstance(value, dict):
            for key in value:
                if key == "governance_authority":
                    errors.append(f"project-governance authority key is not allowed at {path}.{key}")


    return sorted(set(errors))


def validate_path(path: Path) -> list[str]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"unable to read contract: {exc}"]
    if not isinstance(payload, dict):
        return ["contract root must be an object"]
    return validate_contract(payload)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("paths", nargs="+", type=Path)
    args = parser.parse_args()
    failed = False
    for path in args.paths:
        errors = validate_path(path)
        if errors:
            failed = True
            print(f"FAIL {path}")
            for error in errors:
                print(f"  - {error}")
        else:
            print(f"PASS {path}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
