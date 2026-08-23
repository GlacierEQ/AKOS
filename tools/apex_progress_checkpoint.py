#!/usr/bin/env python3
"""Build deterministic Great Stabilizer checkpoints for long execution campaigns."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

CHECKPOINT_SCHEMA = "glaciereq.apex-progress-checkpoint.v1"
CAMPAIGN_SCHEMA = "glaciereq.apex-max-progress-campaign.v1"


def _stable(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"expected object at {path}")
    return payload


def validate_campaign(campaign: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if campaign.get("schema") != CAMPAIGN_SCHEMA:
        errors.append(f"campaign schema must be {CAMPAIGN_SCHEMA}")
    if campaign.get("selection_mode") != "CURRENT_BEST_REVISABLE":
        errors.append("campaign selection_mode must remain CURRENT_BEST_REVISABLE")
    if campaign.get("ambition_policy") != "PRESERVE_OPERATOR_OBJECTIVE_AND_MAKE_IT_RUNNABLE":
        errors.append("campaign must preserve the Operator objective while stabilizing execution")

    routing = campaign.get("family_routing", {})
    if not isinstance(routing, dict) or routing.get("enabled") is not True:
        errors.append("relationship/routing observation must be enabled")
    else:
        if routing.get("role_metadata_creates_project_hierarchy") is not False:
            errors.append("routing role metadata may not create project hierarchy")
        if routing.get("capability_truth_privilege_from_role") is not False:
            errors.append("routing role metadata may not create capability truth privilege")
        if routing.get("recover_heads_from_evidence") is not False:
            errors.append("evidence may not trigger automatic head restoration")

    required = campaign.get("required_checkpoint_fields")
    if not isinstance(required, list) or not required:
        errors.append("required_checkpoint_fields must be non-empty")
    return errors


def skeleton(campaign: dict[str, Any]) -> dict[str, Any]:
    restart = campaign.get("restart_cursor", {})
    return {
        "objective": "",
        "priority": "P1",
        "completed_changes": [],
        "verified_receipts": [],
        "source_heads": [],
        "observed_relationship_changes": [],
        "capability_gains": [],
        "capability_preserved": [],
        "contradictions": [],
        "uncertainties": [],
        "remaining_failures": [],
        "new_discoveries": [],
        "next_ranked_actions": [],
        "restart_cursor": restart.get("next_action_id", ""),
    }


def validate_checkpoint(payload: dict[str, Any], campaign: dict[str, Any]) -> list[str]:
    errors = validate_campaign(campaign)
    required = campaign.get("required_checkpoint_fields", [])
    for key in required:
        if key not in payload:
            errors.append(f"checkpoint missing required field: {key}")

    if payload.get("priority") not in {"P0", "P1", "P2", "P3"}:
        errors.append("priority must be P0, P1, P2, or P3")

    list_fields = [
        "completed_changes",
        "verified_receipts",
        "source_heads",
        "observed_relationship_changes",
        "capability_gains",
        "capability_preserved",
        "contradictions",
        "uncertainties",
        "remaining_failures",
        "new_discoveries",
        "next_ranked_actions",
    ]
    for key in list_fields:
        if key in payload and not isinstance(payload[key], list):
            errors.append(f"{key} must be a list")

    if payload.get("completed_changes") and not payload.get("source_heads"):
        errors.append("completed changes require source_heads for provenance")

    if payload.get("verified_receipts"):
        for index, receipt in enumerate(payload["verified_receipts"]):
            if not isinstance(receipt, dict):
                errors.append(f"verified_receipts[{index}] must be an object")
                continue
            if not receipt.get("kind") or not receipt.get("reference"):
                errors.append(f"verified_receipts[{index}] requires kind and reference")

    for index, contradiction in enumerate(payload.get("contradictions", [])):
        if not isinstance(contradiction, dict):
            errors.append(f"contradictions[{index}] must be an object")
            continue
        if not contradiction.get("proposition"):
            errors.append(f"contradictions[{index}] requires proposition")
        if not contradiction.get("next_decisive_observation"):
            errors.append(f"contradictions[{index}] requires next_decisive_observation")

    for index, uncertainty in enumerate(payload.get("uncertainties", [])):
        if not isinstance(uncertainty, dict):
            errors.append(f"uncertainties[{index}] must be an object")
            continue
        if not uncertainty.get("question"):
            errors.append(f"uncertainties[{index}] requires question")
        if not uncertainty.get("next_action"):
            errors.append(f"uncertainties[{index}] requires next_action")

    if not isinstance(payload.get("restart_cursor"), str) or not payload.get("restart_cursor", "").strip():
        errors.append("restart_cursor must be a non-empty string")

    return sorted(set(errors))


def build_checkpoint(payload: dict[str, Any], campaign: dict[str, Any]) -> dict[str, Any]:
    errors = validate_checkpoint(payload, campaign)
    if errors:
        raise ValueError("; ".join(errors))

    body = {
        "schema": CHECKPOINT_SCHEMA,
        "campaign_id": campaign["campaign_id"],
        "system_identity": campaign.get("system_identity", "AKOS_GREAT_STABILIZER"),
        "selection_mode": campaign["selection_mode"],
        "selection_semantics": campaign.get("selection_semantics"),
        "ambition_policy": campaign.get("ambition_policy"),
        "routing_semantics": campaign.get("family_routing", {}).get("semantics"),
        "epistemic_contract": campaign.get("epistemic_contract"),
        **payload,
    }
    return {**body, "checkpoint_sha256": hashlib.sha256(_stable(body)).hexdigest()}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--campaign",
        type=Path,
        default=Path("manifests/apex_max_progress_campaign.v1.json"),
    )
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--skeleton", action="store_true")
    args = parser.parse_args()

    campaign = load_json(args.campaign)
    campaign_errors = validate_campaign(campaign)
    if campaign_errors:
        for error in campaign_errors:
            print(f"FAIL: {error}")
        return 1

    if args.skeleton:
        result: dict[str, Any] = skeleton(campaign)
    else:
        if not args.input:
            parser.error("--input is required unless --skeleton is used")
        payload = load_json(args.input)
        try:
            result = build_checkpoint(payload, campaign)
        except ValueError as exc:
            print(f"FAIL: {exc}")
            return 1

    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
