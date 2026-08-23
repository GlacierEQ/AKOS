#!/usr/bin/env python3
"""Validate AKOS Great Stabilizer epistemic snapshots without external deps."""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any

SCHEMA = "glaciereq.great-stabilizer-epistemic-snapshot.v1"
SYSTEM_IDENTITY = "AKOS_GREAT_STABILIZER"
CLAIM_STATES = {
    "UNEXAMINED",
    "PROVIDED",
    "OBSERVED",
    "CORROBORATED",
    "INFERRED",
    "HYPOTHESIZED",
    "PROPOSED",
    "CONTRADICTED",
    "REFUTED",
    "STALE",
}
EXECUTION_STATES = {
    "PLANNED",
    "ATTEMPTED",
    "EXECUTED",
    "VERIFIED",
    "COMMITTED",
    "DEPLOYED",
    "OBSERVED_IN_OPERATION",
    "PARTIAL",
    "FAILED",
    "ROLLED_BACK",
}
DIRECTNESS = {
    "DIRECT_SOURCE_OBSERVATION",
    "INSTRUMENTED_OBSERVATION",
    "DERIVED_MEASUREMENT",
    "SOURCE_ASSERTION",
    "MODEL_INFERENCE",
}
READBACK_STATES = {"NOT_APPLICABLE", "PENDING", "OBSERVED", "CONTRADICTED"}


def _is_nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_sha256(value: Any) -> bool:
    if not isinstance(value, str) or len(value) != 64:
        return False
    try:
        int(value, 16)
    except ValueError:
        return False
    return True


def _is_datetime(value: Any) -> bool:
    if not isinstance(value, str) or not value:
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


def _unique_ids(rows: Any, key: str, label: str, errors: list[str]) -> dict[str, dict[str, Any]]:
    if not isinstance(rows, list):
        errors.append(f"{label} must be a list")
        return {}
    result: dict[str, dict[str, Any]] = {}
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            errors.append(f"{label}[{index}] must be an object")
            continue
        value = row.get(key)
        if not _is_nonempty(value):
            errors.append(f"{label}[{index}].{key} is required")
            continue
        if value in result:
            errors.append(f"duplicate {label} id: {value}")
            continue
        result[value] = row
    return result


def validate_snapshot(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    if payload.get("schema") != SCHEMA:
        errors.append(f"schema must be {SCHEMA}")
    if payload.get("system_identity") != SYSTEM_IDENTITY:
        errors.append(f"system_identity must be {SYSTEM_IDENTITY}")

    intent = payload.get("intent")
    if not isinstance(intent, dict):
        errors.append("intent must be an object")
    else:
        for key in ("intent_id", "source_ref", "goal", "expected_outcome"):
            if not _is_nonempty(intent.get(key)):
                errors.append(f"intent.{key} is required")
        if not _is_sha256(intent.get("content_hash")):
            errors.append("intent.content_hash must be sha256")

    claims = _unique_ids(payload.get("claims"), "claim_id", "claims", errors)
    evidence = _unique_ids(payload.get("evidence"), "evidence_id", "evidence", errors)
    contradictions = _unique_ids(
        payload.get("contradictions"), "contradiction_id", "contradictions", errors
    )
    uncertainties = _unique_ids(
        payload.get("uncertainties"), "uncertainty_id", "uncertainties", errors
    )

    for claim_id, claim in claims.items():
        if not _is_nonempty(claim.get("proposition")):
            errors.append(f"claim {claim_id} requires proposition")
        if claim.get("state") not in CLAIM_STATES:
            errors.append(f"claim {claim_id} has invalid state")
        if not _is_nonempty(claim.get("scope")):
            errors.append(f"claim {claim_id} requires scope")
        refs = claim.get("evidence_refs")
        if not isinstance(refs, list):
            errors.append(f"claim {claim_id}.evidence_refs must be a list")
            refs = []
        for ref in refs:
            if ref not in evidence:
                errors.append(f"claim {claim_id} references missing evidence {ref}")
        contradiction_refs = claim.get("contradiction_refs", [])
        if not isinstance(contradiction_refs, list):
            errors.append(f"claim {claim_id}.contradiction_refs must be a list")
        else:
            for ref in contradiction_refs:
                if ref not in contradictions:
                    errors.append(f"claim {claim_id} references missing contradiction {ref}")

        # High epistemic states require real evidence, but inference and hypothesis
        # remain valid states even when evidence is incomplete.
        if claim.get("state") in {"OBSERVED", "CORROBORATED"} and not refs:
            errors.append(f"claim {claim_id} state {claim.get('state')} requires evidence")
        if claim.get("state") == "CORROBORATED":
            groups = {
                evidence[ref].get("independence_group")
                for ref in refs
                if ref in evidence and evidence[ref].get("independence_group")
            }
            if len(groups) < 2:
                errors.append(
                    f"claim {claim_id} CORROBORATED requires at least two independent evidence groups"
                )

    for evidence_id, row in evidence.items():
        if not _is_nonempty(row.get("source_ref")):
            errors.append(f"evidence {evidence_id} requires source_ref")
        if not _is_datetime(row.get("observed_at")):
            errors.append(f"evidence {evidence_id}.observed_at must be date-time")
        if row.get("directness") not in DIRECTNESS:
            errors.append(f"evidence {evidence_id} has invalid directness")
        if not _is_nonempty(row.get("scope")):
            errors.append(f"evidence {evidence_id} requires scope")
        if not isinstance(row.get("known_limits"), list):
            errors.append(f"evidence {evidence_id}.known_limits must be a list")
        sha = row.get("sha256")
        if sha is not None and not _is_sha256(sha):
            errors.append(f"evidence {evidence_id}.sha256 must be sha256 or null")
        for ref in row.get("supports_claim_refs", []):
            if ref not in claims:
                errors.append(f"evidence {evidence_id} supports missing claim {ref}")
        for ref in row.get("contradicts_claim_refs", []):
            if ref not in claims:
                errors.append(f"evidence {evidence_id} contradicts missing claim {ref}")

    for contradiction_id, row in contradictions.items():
        refs = row.get("claim_refs")
        if not isinstance(refs, list) or len(set(refs)) < 2:
            errors.append(f"contradiction {contradiction_id} requires at least two unique claim_refs")
            refs = []
        for ref in refs:
            if ref not in claims:
                errors.append(f"contradiction {contradiction_id} references missing claim {ref}")
        if not _is_nonempty(row.get("proposition")):
            errors.append(f"contradiction {contradiction_id} requires proposition")
        if not _is_nonempty(row.get("scope_overlap")):
            errors.append(f"contradiction {contradiction_id} requires scope_overlap")
        if not _is_nonempty(row.get("next_decisive_observation")):
            errors.append(f"contradiction {contradiction_id} requires next_decisive_observation")
        if not isinstance(row.get("safe_forward_actions"), list):
            errors.append(f"contradiction {contradiction_id}.safe_forward_actions must be a list")

    for uncertainty_id, row in uncertainties.items():
        for key in ("question", "why_material", "next_action"):
            if not _is_nonempty(row.get(key)):
                errors.append(f"uncertainty {uncertainty_id} requires {key}")
        if not isinstance(row.get("missing_evidence"), list):
            errors.append(f"uncertainty {uncertainty_id}.missing_evidence must be a list")
        priority = row.get("information_gain_priority")
        if not isinstance(priority, (int, float)) or isinstance(priority, bool) or priority < 0:
            errors.append(f"uncertainty {uncertainty_id}.information_gain_priority must be >= 0")
        for ref in row.get("claim_refs", []):
            if ref not in claims:
                errors.append(f"uncertainty {uncertainty_id} references missing claim {ref}")

    execution = payload.get("execution")
    if not isinstance(execution, dict):
        errors.append("execution must be an object")
    else:
        if execution.get("state") not in EXECUTION_STATES:
            errors.append("execution.state is invalid")
        if not isinstance(execution.get("objective_preserved"), bool):
            errors.append("execution.objective_preserved must be boolean")
        if execution.get("readback_state") not in READBACK_STATES:
            errors.append("execution.readback_state is invalid")
        if execution.get("state") == "OBSERVED_IN_OPERATION" and execution.get("readback_state") != "OBSERVED":
            errors.append("OBSERVED_IN_OPERATION requires readback_state=OBSERVED")
        if execution.get("state") in {"FAILED", "ROLLED_BACK"} and not execution.get("next_action"):
            errors.append("FAILED or ROLLED_BACK execution requires next_action")

    return sorted(set(errors))


def validate_path(path: Path) -> list[str]:
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"unable to read snapshot: {exc}"]
    if not isinstance(payload, dict):
        return ["snapshot root must be an object"]
    return validate_snapshot(payload)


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
