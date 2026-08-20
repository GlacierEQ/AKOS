#!/usr/bin/env python3
"""Build a deterministic estate-wide APEX capability graph from repository contracts."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from validate_apex_capability_evolution import validate_contract

GRAPH_SCHEMA = "glaciereq.apex-capability-estate-graph.v1"
SELECTION_MODE = "CURRENT_BEST_REVISABLE"


def _stable(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def load_contract(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"contract root must be an object: {path}")
    errors = validate_contract(payload)
    if errors:
        raise ValueError(f"invalid capability contract {path}: " + "; ".join(errors))
    return payload


def build_graph(contracts: list[dict[str, Any]]) -> dict[str, Any]:
    repositories: list[dict[str, Any]] = []
    capabilities: dict[str, dict[str, list[dict[str, Any]]]] = {}

    def node(capability: str) -> dict[str, list[dict[str, Any]]]:
        return capabilities.setdefault(
            capability,
            {"selections": [], "challengers": [], "donors": [], "targets": []},
        )

    for contract in sorted(contracts, key=lambda row: row["repository"]):
        repository = contract["repository"]
        repositories.append(
            {
                "repository": repository,
                "verified_checkpoint_head": contract["evidence"]["verified_checkpoint_head"],
                "selected_capability_count": len(contract["selection"]["capabilities"]),
                "challenger_count": len(contract["challengers"]),
                "donor_count": len(contract["capability_donors"]),
                "target_count": len(contract["target"]["items"]),
            }
        )

        for selection in contract["selection"]["capabilities"]:
            node(selection["capability"])["selections"].append(
                {
                    "repository": repository,
                    "implementation_refs": selection["implementation_refs"],
                    "evidence_refs": selection["evidence_refs"],
                    "reason": selection["reason"],
                    "known_limits": selection.get("known_limits", []),
                }
            )

        for challenger in contract["challengers"]:
            capability = challenger.get("capability")
            if isinstance(capability, str) and capability:
                node(capability)["challengers"].append({"repository": repository, **challenger})

        for donor in contract["capability_donors"]:
            values = donor.get("unique_value", [])
            for capability in values if isinstance(values, list) else []:
                if isinstance(capability, str) and capability:
                    node(capability)["donors"].append({"repository": repository, **donor})

        for target in contract["target"]["items"]:
            capability = target.get("capability")
            if isinstance(capability, str) and capability:
                node(capability)["targets"].append({"repository": repository, **target})

    normalized_capabilities = {
        capability: {
            key: sorted(rows, key=lambda row: (row.get("repository", ""), json.dumps(row, sort_keys=True)))
            for key, rows in value.items()
        }
        for capability, value in sorted(capabilities.items())
    }

    body = {
        "schema": GRAPH_SCHEMA,
        "selection_mode": SELECTION_MODE,
        "repository_count": len(repositories),
        "repositories": repositories,
        "capability_count": len(normalized_capabilities),
        "capabilities": normalized_capabilities,
        "invariants": {
            "selection_is_capability_scoped": True,
            "selections_remain_challengeable": True,
            "capability_donors_are_preserved": True,
            "targets_remain_visible_until_realized_replaced_or_explicitly_retired": True,
        },
    }
    return {**body, "graph_sha256": hashlib.sha256(_stable(body)).hexdigest()}


def compare_graphs(previous: dict[str, Any], current: dict[str, Any]) -> dict[str, Any]:
    before = set(previous.get("capabilities", {}))
    after = set(current.get("capabilities", {}))
    lost_capabilities = sorted(before - after)

    lost_selected_routes: list[dict[str, str]] = []
    lost_donors: list[dict[str, str]] = []
    for capability in sorted(before & after):
        old_node = previous["capabilities"].get(capability, {})
        new_node = current["capabilities"].get(capability, {})
        old_selected = {row.get("repository", "") for row in old_node.get("selections", [])}
        new_selected = {row.get("repository", "") for row in new_node.get("selections", [])}
        for repository in sorted(old_selected - new_selected):
            lost_selected_routes.append({"capability": capability, "repository": repository})
        old_donor_pairs = {
            (row.get("repository", ""), row.get("source", "")) for row in old_node.get("donors", [])
        }
        new_donor_pairs = {
            (row.get("repository", ""), row.get("source", "")) for row in new_node.get("donors", [])
        }
        for repository, source in sorted(old_donor_pairs - new_donor_pairs):
            lost_donors.append({"capability": capability, "repository": repository, "source": source})

    return {
        "lost_capabilities": lost_capabilities,
        "lost_selected_routes": lost_selected_routes,
        "lost_donors": lost_donors,
        "requires_review": bool(lost_capabilities or lost_selected_routes or lost_donors),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("contracts", nargs="+", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--previous", type=Path)
    args = parser.parse_args()

    graph = build_graph([load_contract(path) for path in args.contracts])
    if args.previous:
        previous = json.loads(args.previous.read_text(encoding="utf-8"))
        graph["semantic_loss_check"] = compare_graphs(previous, graph)

    rendered = json.dumps(graph, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")

    if graph.get("semantic_loss_check", {}).get("requires_review"):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
