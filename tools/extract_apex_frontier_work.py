#!/usr/bin/env python3
"""Convert APEX target frontiers and challengers into deterministic engineering work items."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

SCHEMA = "glaciereq.apex-frontier-work.v1"


def _stable(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def extract_work(
    graph: dict[str, Any],
    objective: dict[str, Any] | None = None,
    *,
    objective_plan: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Keep capability discovery distinct from executable, objective-bound frontiers."""
    if not isinstance(graph.get("capabilities"), dict):
        raise ValueError("capability graph must contain a capabilities object")
    if objective is not None and objective_plan is not None:
        raise ValueError("supply objective or objective_plan, not both")

    requested: set[str] | None = None
    required: set[str] = set()
    objective_id: str | None = None
    objective_hash: str | None = None
    plan_hash: str | None = None
    constraints: list[Any] = []

    if objective_plan is not None:
        if not isinstance(objective_plan, dict) or objective_plan.get("schema") != "glaciereq.apex-objective-plan.v1":
            raise ValueError("valid bound objective plan is required")
        if objective_plan.get("estate_graph_sha256") != graph.get("graph_sha256"):
            raise ValueError("objective plan estate graph revision does not match this estate graph")
        plan_hash = objective_plan.get("plan_sha256")
        check_body = {k: v for k, v in objective_plan.items() if k != "plan_sha256"}
        if plan_hash != hashlib.sha256(_stable(check_body)).hexdigest():
            raise ValueError("objective plan hash mismatch")
        objective_id = objective_plan.get("objective_id")
        requests = objective_plan.get("capabilities")
        constraints = list(objective_plan.get("constraints", []))
    elif objective is not None:
        if not isinstance(objective, dict) or objective.get("schema") != "glaciereq.apex-objective.v1":
            raise ValueError("valid bound Operator objective is required")
        objective_id = objective.get("objective_id")
        requests = objective.get("required_capabilities")
        constraints = list(objective.get("constraints", []))
        objective_hash = hashlib.sha256(_stable(objective)).hexdigest()
    else:
        requests = None  # Explicit discovery only, never implicit mission authority.

    if objective is not None or objective_plan is not None:
        if requests is None:
            raise ValueError("objective must specify required_capabilities")
        if not isinstance(objective_id, str) or not objective_id.strip():
            raise ValueError("nonempty objective_id is required")
        if not isinstance(requests, list) or not requests:
            raise ValueError("objective must specify required_capabilities")
        requested = set()
        for request in requests:
            if not isinstance(request, dict) or not isinstance(request.get("capability"), str):
                raise ValueError("invalid requested capability")
            capability = request["capability"].strip()
            if not capability:
                raise ValueError("empty requested capability")
            requested.add(capability)
            if request.get("required", True):
                required.add(capability)

    items: list[dict[str, Any]] = []
    capabilities = graph["capabilities"]
    for capability, node in sorted(capabilities.items()):
        if requested is not None and capability not in requested:
            continue
        if not isinstance(node, dict):
            raise ValueError(f"invalid capability entry: {capability}")
        selections = node.get("selections", [])
        challengers = node.get("challengers", [])
        targets = node.get("targets", [])
        scoped = requested is not None
        if scoped:
            prefix_action = f"Objective {objective_id}, capability {capability}: "
        else:
            prefix_action = f"Discovery only for capability {capability}; no objective bound, do not execute: "
        for challenger in challengers:
            items.append(
                {
                    "work_id": f"challenge::{challenger.get('repository','unknown')}::{capability}",
                    "kind": "CHALLENGER_ADVANCEMENT",
                    "capability": capability,
                    "repository": challenger.get("repository"),
                    "state": challenger.get("state"),
                    "source_refs": challenger.get("source_refs", []),
                    "proof_required": challenger.get("promotion_requires", []),
                    "selected_route_exists": bool(selections),
                    "objective_id": objective_id,
                    "objective_bound": scoped,
                    "execution_authorized": False,
                    "next_action": prefix_action + (
                        "implement or strengthen missing proof, benchmark current selected route, preserve donor differences, verify, then continue objective-bound work"
                        if scoped else "inspect evidence and capability lineage without creating an Operator mission"
                    ),
                }
            )

        for target in targets:
            state = target.get("state", "UNSPECIFIED")
            if state in {"VERIFIED", "COMPLETE", "RETIRED"}:
                continue
            items.append(
                {
                    "work_id": f"frontier::{target.get('repository','unknown')}::{capability}",
                    "kind": "TARGET_FRONTIER_ADVANCEMENT",
                    "capability": capability,
                    "repository": target.get("repository"),
                    "state": state,
                    "origin": target.get("origin"),
                    "note": target.get("note", ""),
                    "selected_route_exists": bool(selections),
                    "challenger_exists": bool(challengers),
                    "objective_id": objective_id,
                    "objective_bound": scoped,
                    "execution_authorized": False,
                    "next_action": prefix_action + (
                        "advance this objective-bound capability by verified capability gain, dependency unlock and preservation of strengths; compare existing mechanisms, bind evidence, and continue authorized objective-bound work"
                        if scoped else "inspect candidate proof and preserve lineage; do not treat an estate target as a bound mission"
                    ),
                }
            )

    priority_order = {
        "IMPLEMENTED_RESEARCH_PLANE": 0,
        "PARTIALLY_IMPLEMENTED_TARGET": 1,
        "RESEARCH_CHALLENGER": 1,
        "PARTIAL_CHALLENGER": 1,
        "TARGET_CHALLENGER": 2,
        "UNVERIFIED_TARGET": 3,
    }
    items.sort(
        key=lambda row: (
            priority_order.get(str(row.get("state")), 9),
            row.get("repository") or "",
            row["capability"],
            row["kind"],
        )
    )
    body = {
        "schema": SCHEMA,
        "estate_graph_sha256": graph.get("graph_sha256"),
        "objective_id": objective_id,
        "objective_bound": requested is not None,
        "objective_sha256": objective_hash,
        "objective_plan_sha256": plan_hash,
        "requested_capabilities": sorted(requested) if requested is not None else [],
        "unmapped_required_capabilities": sorted(required - set(capabilities)),
        "objective_constraints": constraints,
        "item_count": len(items),
        "items": items,
        "rule": (
            "Objective-bound work is limited to explicitly requested capabilities; source evidence, graph targets and plan presence never independently authorize execution"
            if requested is not None else
            "Unbound capability discovery only; emitted candidates are not Operator instructions and must never trigger execution"
        ),
    }
    return {**body, "work_queue_sha256": hashlib.sha256(_stable(body)).hexdigest()}

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--graph", required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--objective", type=Path)
    mode.add_argument("--objective-plan", type=Path)
    mode.add_argument("--discovery-only", action="store_true")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    graph = json.loads(args.graph.read_text(encoding="utf-8"))
    objective = json.loads(args.objective.read_text(encoding="utf-8")) if args.objective else None
    objective_plan = (
        json.loads(args.objective_plan.read_text(encoding="utf-8"))
        if args.objective_plan else None
    )
    result = extract_work(graph, objective, objective_plan=objective_plan)
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
