#!/usr/bin/env python3
"""Plan an objective against an APEX estate capability graph without inventing rank."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

OBJECTIVE_SCHEMA = "glaciereq.apex-objective.v1"
PLAN_SCHEMA = "glaciereq.apex-objective-plan.v1"


def _stable(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode(
        "utf-8"
    )


def _route_indicators(node: dict[str, Any]) -> dict[str, int]:
    selections = node.get("selections", [])
    return {
        "selected_route_count": len(selections),
        "selected_implementation_ref_count": sum(
            len(row.get("implementation_refs", [])) for row in selections
        ),
        "selected_evidence_ref_count": sum(len(row.get("evidence_refs", [])) for row in selections),
        "known_limit_count": sum(len(row.get("known_limits", [])) for row in selections),
        "challenger_count": len(node.get("challengers", [])),
        "donor_count": len(node.get("donors", [])),
        "target_count": len(node.get("targets", [])),
    }


def plan_objective(graph: dict[str, Any], objective: dict[str, Any]) -> dict[str, Any]:
    if objective.get("schema") != OBJECTIVE_SCHEMA:
        raise ValueError(f"objective schema must be {OBJECTIVE_SCHEMA}")
    required = objective.get("required_capabilities")
    if not isinstance(required, list) or not required:
        raise ValueError("objective requires at least one capability")

    capability_index = graph.get("capabilities", {})
    if not isinstance(capability_index, dict):
        raise ValueError("estate graph capabilities must be an object")

    rows: list[dict[str, Any]] = []
    required_gaps: list[str] = []
    composition_candidates: list[dict[str, Any]] = []

    for request in required:
        capability = request["capability"]
        node = capability_index.get(capability, {})
        selections = node.get("selections", []) if isinstance(node, dict) else []
        challengers = node.get("challengers", []) if isinstance(node, dict) else []
        donors = node.get("donors", []) if isinstance(node, dict) else []
        targets = node.get("targets", []) if isinstance(node, dict) else []

        if selections:
            state = "SELECTED_ROUTE_AVAILABLE"
            if len(selections) > 1:
                state = "MULTIPLE_SELECTED_ROUTES_COMPARE_OR_COMPOSE"
        elif challengers:
            state = "CHALLENGER_AVAILABLE_NO_SELECTED_ROUTE"
        elif targets:
            state = "TARGET_FRONTIER_GAP"
        else:
            state = "UNMAPPED_CAPABILITY_GAP"

        if request.get("required", True) and not selections:
            required_gaps.append(capability)

        row = {
            "capability": capability,
            "priority": request["priority"],
            "required": request.get("required", True),
            "state": state,
            "selections": selections,
            "challengers": challengers,
            "donors": donors,
            "targets": targets,
            "fitness_indicators": _route_indicators(node if isinstance(node, dict) else {}),
        }
        rows.append(row)

        providers = sorted(
            {entry.get("repository") for entry in selections if entry.get("repository")}
        )
        donor_repositories = sorted(
            {entry.get("repository") for entry in donors if entry.get("repository")}
        )
        if len(providers) > 1 or (providers and donor_repositories):
            composition_candidates.append(
                {
                    "capability": capability,
                    "selected_providers": providers,
                    "donor_repositories": donor_repositories,
                    "reason": "multiple providers or donor mechanisms exist; compare composition before replacement",
                }
            )

    body = {
        "schema": PLAN_SCHEMA,
        "objective_id": objective["objective_id"],
        "description": objective.get("description", ""),
        "constraints": objective.get("constraints", []),
        "selection_mode": graph.get("selection_mode"),
        "estate_graph_sha256": graph.get("graph_sha256"),
        "capabilities": rows,
        "required_gaps": sorted(required_gaps),
        "composition_candidates": composition_candidates,
        "ready_for_execution": not required_gaps,
        "decision_rule": "use evidence-backed capability routes for this objective; compare challengers and donor compositions before replacement; do not infer permanent repository rank",
    }
    return {**body, "plan_sha256": hashlib.sha256(_stable(body)).hexdigest()}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--graph", required=True, type=Path)
    parser.add_argument("--objective", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()

    graph = json.loads(args.graph.read_text(encoding="utf-8"))
    objective = json.loads(args.objective.read_text(encoding="utf-8"))
    plan = plan_objective(graph, objective)
    rendered = json.dumps(plan, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0 if plan["ready_for_execution"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
