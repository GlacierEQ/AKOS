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


def extract_work(graph: dict[str, Any]) -> dict[str, Any]:
    items: list[dict[str, Any]] = []
    capabilities = graph.get("capabilities", {})
    for capability, node in sorted(capabilities.items()):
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
                    "next_action": "implement or strengthen missing proof, benchmark against current selected route, preserve donor differences, then issue promotion-review receipt",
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
                    "next_action": "build the strongest coherent proof-bearing implementation by verified capability gain, dependency unlock, and preservation of existing strengths; compare against existing mechanisms, bind evidence without erasing target lineage, and continue through reachable work toward the Operator outcome",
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
        "item_count": len(items),
        "items": items,
        "rule": "frontier work advances capability and proof; it does not convert aspiration into a current claim until evidence is bound",
    }
    return {**body, "work_queue_sha256": hashlib.sha256(_stable(body)).hexdigest()}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--graph", required=True, type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    graph = json.loads(args.graph.read_text(encoding="utf-8"))
    result = extract_work(graph)
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
