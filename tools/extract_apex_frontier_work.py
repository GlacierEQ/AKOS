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


def extract_work(graph: dict[str, Any], objective: dict[str, Any]) -> dict[str, Any]:
    """Emit only work explicitly bound to the requested Operator objective."""
    if not isinstance(objective, dict) or objective.get("schema") != "glaciereq.apex-objective.v1":
        raise ValueError("valid bound Operator objective is required")
    objective_id = objective.get("objective_id")
    requests = objective.get("required_capabilities")
    if not isinstance(objective_id, str) or not objective_id.strip():
        raise ValueError("nonempty objective_id is required")
    if not isinstance(requests, list) or not requests:
        raise ValueError("objective must specify required_capabilities")
    requested: set[str] = set()
    required: set[str] = set()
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
    capabilities = graph.get("capabilities", {})
    if not isinstance(capabilities, dict):
        raise ValueError("capability graph must contain a capabilities object")
    for capability, node in sorted(capabilities.items()):
        if capability not in requested:
            continue
        if not isinstance(node, dict):
            raise ValueError(f"invalid capability entry: {capability}")
        selections = node.get("selections", [])
        challengers = node.get("challengers", [])
        targets = node.get("targets", [])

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
                    "next_action": "for the bound Operator objective, implement or strengthen missing proof for this capability, benchmark against current selected route, preserve donor differences, issue promotion-review receipt, and continue other authorized objective-bound work",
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
                    "next_action": "advance this objective-bound capability by verified capability gain, dependency unlock, and preservation of strengths; compare existing mechanisms, bind provenance, and continue through authorized objective-bound work, never unscoped estate targets",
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
        "objective_sha256": hashlib.sha256(_stable(objective)).hexdigest(),
        "requested_capabilities": sorted(requested),
        "unmapped_required_capabilities": sorted(required - set(capabilities)),
        "objective_constraints": list(objective.get("constraints", [])),
        "item_count": len(items),
        "items": items,
        "rule": "generate work only for the bound Operator objective and its explicitly requested capabilities; neither a graph target nor a local tool operation authorizes expansion or certifies completion",
    }
    return {**body, "work_queue_sha256": hashlib.sha256(_stable(body)).hexdigest()}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--graph", required=True, type=Path)
    parser.add_argument("--objective", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    graph = json.loads(args.graph.read_text(encoding="utf-8"))
    objective = json.loads(args.objective.read_text(encoding="utf-8"))
    result = extract_work(graph, objective)
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
