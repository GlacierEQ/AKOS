#!/usr/bin/env python3
"""Build a deterministic estate-wide epistemic capability graph.

The graph aggregates observed capability, evidence, routing metadata, challengers,
donors, targets, and lineage. It detects meaningful changes without converting a
previous routing topology into a restoration requirement.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from validate_apex_capability_evolution import validate_contract

GRAPH_SCHEMA = "glaciereq.apex-capability-estate-graph.v2"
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
    families: dict[str, dict[str, Any]] = {}

    def node(capability: str) -> dict[str, list[dict[str, Any]]]:
        return capabilities.setdefault(
            capability,
            {"selections": [], "challengers": [], "donors": [], "targets": []},
        )

    def family_node(family_id: str) -> dict[str, Any]:
        return families.setdefault(
            family_id,
            {
                "members": [],
                "reported_ingress_repositories": [],
                "self_described_heads": [],
                "routable_capabilities": [],
                "invocation_surfaces": [],
            },
        )

    for contract in sorted(contracts, key=lambda row: row["repository"]):
        repository = contract["repository"]
        routing = contract.get("family_routing") if isinstance(contract.get("family_routing"), dict) else None
        repositories.append(
            {
                "repository": repository,
                "verified_checkpoint_head": contract["evidence"]["verified_checkpoint_head"],
                "selected_capability_count": len(contract["selection"]["capabilities"]),
                "challenger_count": len(contract["challengers"]),
                "donor_count": len(contract["capability_donors"]),
                "target_count": len(contract["target"]["items"]),
                "family_id": routing.get("family_id") if routing else None,
                "reported_family_role": routing.get("role") if routing else None,
                "reported_ingress_repository": routing.get("head_repository") if routing else None,
            }
        )

        if routing and isinstance(routing.get("family_id"), str) and routing["family_id"]:
            family_id = routing["family_id"]
            family = family_node(family_id)
            member = {
                "repository": repository,
                "reported_role": routing.get("role"),
                "reported_ingress_repository": routing.get("head_repository"),
                "mastered_capabilities": routing.get("mastered_capabilities", []),
                "routable_capabilities": routing.get("routable_capabilities", []),
                "invocation_surfaces": routing.get("invocation_surfaces", []),
                "relationship_semantics": "OBSERVED_OR_DECLARED_ROUTING_METADATA_NOT_PROJECT_AUTHORITY",
            }
            family["members"].append(member)
            ingress = routing.get("head_repository")
            if isinstance(ingress, str) and ingress:
                family["reported_ingress_repositories"].append(ingress)
            if routing.get("role") == "HEAD":
                family["self_described_heads"].append(repository)
            family["routable_capabilities"].extend(routing.get("routable_capabilities", []))
            family["invocation_surfaces"].extend(routing.get("invocation_surfaces", []))

        for selection in contract["selection"]["capabilities"]:
            node(selection["capability"])["selections"].append(
                {
                    "repository": repository,
                    "implementation_refs": selection["implementation_refs"],
                    "evidence_refs": selection["evidence_refs"],
                    "reason": selection["reason"],
                    "known_limits": selection.get("known_limits", []),
                    "semantics": "CURRENT_EXECUTION_ROUTE_METADATA",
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

    normalized_families: dict[str, Any] = {}
    for family_id, family in sorted(families.items()):
        normalized_families[family_id] = {
            "members": sorted(family["members"], key=lambda row: row["repository"]),
            "reported_ingress_repositories": sorted(set(family["reported_ingress_repositories"])),
            "self_described_heads": sorted(set(family["self_described_heads"])),
            "routable_capabilities": sorted(set(family["routable_capabilities"])),
            "invocation_surfaces": sorted(set(family["invocation_surfaces"])),
            "semantics": "EPISTEMIC_ROUTING_OBSERVATION_ONLY",
        }

    body = {
        "schema": GRAPH_SCHEMA,
        "selection_mode": SELECTION_MODE,
        "graph_semantics": "EPISTEMIC_CAPABILITY_MAP_NOT_ESTATE_CONSTITUTION",
        "repository_count": len(repositories),
        "repositories": repositories,
        "family_count": len(normalized_families),
        "families": normalized_families,
        "capability_count": len(normalized_capabilities),
        "capabilities": normalized_capabilities,
        "invariants": {
            "routing_metadata_does_not_create_hierarchy": True,
            "routing_privilege_does_not_create_capability_truth_privilege": True,
            "selection_is_execution_metadata_not_project_primacy": True,
            "selections_remain_challengeable": True,
            "capability_donors_are_preserved": True,
            "projection_repetition_is_not_corroboration": True,
            "observed_routing_change_is_investigation_signal_not_restoration_order": True,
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

    old_families = previous.get("families", {}) if isinstance(previous.get("families"), dict) else {}
    new_families = current.get("families", {}) if isinstance(current.get("families"), dict) else {}
    lost_families = sorted(set(old_families) - set(new_families))
    lost_family_members: list[dict[str, str]] = []
    changed_routing_observations: list[dict[str, Any]] = []
    for family_id in sorted(set(old_families) & set(new_families)):
        old_members = {row.get("repository", "") for row in old_families[family_id].get("members", [])}
        new_members = {row.get("repository", "") for row in new_families[family_id].get("members", [])}
        for repository in sorted(old_members - new_members):
            lost_family_members.append({"family_id": family_id, "repository": repository})

        old_ingress = sorted(old_families[family_id].get("reported_ingress_repositories", []))
        new_ingress = sorted(new_families[family_id].get("reported_ingress_repositories", []))
        old_heads = sorted(old_families[family_id].get("self_described_heads", []))
        new_heads = sorted(new_families[family_id].get("self_described_heads", []))
        if old_ingress != new_ingress or old_heads != new_heads:
            changed_routing_observations.append(
                {
                    "family_id": family_id,
                    "before_reported_ingress": old_ingress,
                    "after_reported_ingress": new_ingress,
                    "before_self_described_heads": old_heads,
                    "after_self_described_heads": new_heads,
                    "semantics": "INVESTIGATE_CHANGE_DO_NOT_AUTO_RESTORE",
                }
            )

    requires_review = bool(
        lost_capabilities
        or lost_selected_routes
        or lost_donors
        or lost_families
        or lost_family_members
        or changed_routing_observations
    )
    return {
        "lost_capabilities": lost_capabilities,
        "lost_selected_routes": lost_selected_routes,
        "lost_donors": lost_donors,
        "lost_families": lost_families,
        "lost_family_members": lost_family_members,
        "changed_routing_observations": changed_routing_observations,
        "requires_review": requires_review,
        "review_semantics": "EPISTEMIC_CHANGE_REVIEW_NOT_TOPOLOGY_RESTORATION",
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
