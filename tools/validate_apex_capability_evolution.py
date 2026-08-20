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
        if apex.get("selection_mode") != SELECTION_MODE:
            errors.append("apex selection_mode must remain CURRENT_BEST_REVISABLE")
        if apex.get("operator_objective_precedence") is not True:
            errors.append("operator_objective_precedence must be true")
        if apex.get("capability_donor_preservation") is not True:
            errors.append("capability_donor_preservation must be true")

    selection = payload.get("selection", {})
    if not isinstance(selection, dict):
        errors.append("selection must be an object")
    else:
        if selection.get("mode") != SELECTION_MODE:
            errors.append("selection mode must remain CURRENT_BEST_REVISABLE")
        if selection.get("challengeable") is not True:
            errors.append("current selection must remain challengeable")
        capabilities = selection.get("capabilities")
        if not isinstance(capabilities, list) or not capabilities:
            errors.append("selection.capabilities must be a non-empty list")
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
        if not evidence.get("verified_checkpoint_head"):
            errors.append("evidence.verified_checkpoint_head is required")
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
        if isinstance(value, str):
            lowered = value.lower()
            if RETIRED_TOKEN in lowered:
                errors.append(f"retired authority token survives at {path}")
            if RETIRED_CONTRACT in value:
                errors.append(f"retired freeze contract survives at {path}")
        if isinstance(value, dict):
            for key in value:
                lowered_key = str(key).lower()
                if RETIRED_TOKEN in lowered_key:
                    errors.append(f"retired authority key survives at {path}.{key}")
                if key == "governance_authority":
                    errors.append(f"retired governance_authority key survives at {path}.{key}")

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
