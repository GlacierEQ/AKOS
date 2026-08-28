#!/usr/bin/env python3
"""Evaluate whether an APEX challenger has enough bound evidence for promotion review."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

SCHEMA = "glaciereq.apex-challenger-review.v1"
EVIDENCE_SCHEMA = "glaciereq.apex-challenger-evidence.v1"


def _stable(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


def review(contract: dict[str, Any], capability: str, evidence: dict[str, Any]) -> dict[str, Any]:
    if evidence.get("schema") != EVIDENCE_SCHEMA:
        raise ValueError(f"evidence schema must be {EVIDENCE_SCHEMA}")
    challengers = [
        row for row in contract.get("challengers", []) if row.get("capability") == capability
    ]
    if not challengers:
        raise ValueError(f"no challenger registered for capability {capability}")
    if len(challengers) > 1:
        challenger_id = evidence.get("challenger_id")
        if not challenger_id:
            raise ValueError("multiple challengers exist; evidence must provide challenger_id")
        challengers = [row for row in challengers if row.get("id") == challenger_id]
        if not challengers:
            raise ValueError("challenger_id did not match registered challenger")
    challenger = challengers[0]

    requirements = challenger.get("promotion_requires", [])
    satisfied = set(evidence.get("satisfied_requirements", []))
    missing = [requirement for requirement in requirements if requirement not in satisfied]
    proof_refs = evidence.get("proof_refs", [])
    benchmark_refs = evidence.get("benchmark_refs", [])
    semantic_loss = evidence.get("semantic_loss_review", {})
    loss_clean = semantic_loss.get("requires_review") is False

    errors: list[str] = []
    if missing:
        errors.append("missing declared promotion requirements")
    if not proof_refs:
        errors.append("no proof references bound")
    if evidence.get("challenger_head_sha") in (None, ""):
        errors.append("challenger head SHA is required")
    if evidence.get("current_selection_head_sha") in (None, ""):
        errors.append("current selection head SHA is required")
    if not isinstance(semantic_loss, dict) or "requires_review" not in semantic_loss:
        errors.append("semantic-loss review is required")
    elif not loss_clean:
        errors.append("semantic-loss review requires human resolution")

    current_selection = [
        row
        for row in contract.get("selection", {}).get("capabilities", [])
        if row.get("capability") == capability
    ]
    body = {
        "schema": SCHEMA,
        "repository": contract.get("repository"),
        "capability": capability,
        "challenger": challenger,
        "current_selection": current_selection,
        "challenger_head_sha": evidence.get("challenger_head_sha"),
        "current_selection_head_sha": evidence.get("current_selection_head_sha"),
        "declared_requirements": requirements,
        "satisfied_requirements": sorted(satisfied),
        "missing_requirements": missing,
        "proof_refs": proof_refs,
        "benchmark_refs": benchmark_refs,
        "semantic_loss_review": semantic_loss,
        "status": "ELIGIBLE_FOR_PROMOTION_REVIEW" if not errors else "NOT_READY",
        "errors": errors,
        "rule": "eligibility permits comparison and selection review; it never auto-promotes or discards the incumbent or donors",
    }
    return {**body, "review_sha256": hashlib.sha256(_stable(body)).hexdigest()}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--contract", required=True, type=Path)
    parser.add_argument("--capability", required=True)
    parser.add_argument("--evidence", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    contract = json.loads(args.contract.read_text(encoding="utf-8"))
    evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
    result = review(contract, args.capability, evidence)
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0 if result["status"] == "ELIGIBLE_FOR_PROMOTION_REVIEW" else 2


if __name__ == "__main__":
    raise SystemExit(main())
