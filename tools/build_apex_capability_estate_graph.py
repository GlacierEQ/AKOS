#!/usr/bin/env python3
"""Build a deterministic estate-wide APEX capability and family-routing graph."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

from validate_apex_capability_evolution import validate_contract

GRAPH_SCHEMA = "glaciereq.apex-capability-estate-graph.v2"
TOPOLOGY_SCHEMA = "glaciereq.apex-family-topology-recovery.v1"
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


def load_family_topology(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"family topology root must be an object: {path}")
    if payload.get("schema") != TOPOLOGY_SCHEMA:
        raise ValueError(f"family topology schema must be {TOPOLOGY_SCHEMA}")
    if payload.get("selection_mode") != SELECTION_MODE:
        raise ValueError("family topology selection mode must remain CURRENT_BEST_REVISABLE")
    families = payload.get("families")
    if not isinstance(families, list):
        raise ValueError("family topology families must be a list")
    return payload


def _normalized_recovered_member(value: Any, routing_head: str | None) -> dict[str, Any] | None:
    if isinstance(value, str) and value:
        return {"repository": value, "role": "MEMBER", "source": "recovery_manifest"}
    if not isinstance(value, dict):
        return None
    repository = value.get("repository")
    if not isinstance(repository, str) or not repository:
        return None
    role = str(value.get("role") or "MEMBER")
    if routing_head and repository == routing_head:
        role = "HEAD"
    return {**value, "repository": repository, "role": role, "source": "recovery_manifest"}


def merge_recovered_topology(
    families: dict[str, dict[str, Any]],
    topology: dict[str, Any] | None,
) -> dict[str, dict[str, Any]]:
    if topology is None:
        return families

    for recovered in topology.get("families", []):
        if not isinstance(recovered, dict):
            continue
        family_id = recovered.get("family_id")
        if not isinstance(family_id, str) or not family_id:
            raise ValueError("recovered family is missing family_id")
        routing_head = recovered.get("routing_head")
        if routing_head is not None and not isinstance(routing_head, str):
            raise ValueError(f"family {family_id} routing_head must be string or null")

        family = families.setdefault(
            family_id,
            {
                "head_repository": None,
                "members": [],
                "mastered_routing_capabilities": [],
                "routable_capabilities": [],
                "invocation_surfaces": [],
            },
        )
        existing_head = family.get("head_repository")
        if existing_head and routing_head and existing_head != routing_head:
            family.setdefault("routing_candidates", [])
            family["routing_candidates"] = sorted(set(
                [str(existing_head), str(routing_head), *family["routing_candidates"]]
            ))
            family.setdefault("topology_notices", []).append({
                "kind": "ROUTING_CANDIDATE_DIVERGENCE",
                "contract_route": existing_head,
                "recovered_route": routing_head,
                "effect": "compare_compose_reconcile_continue",
                "global_veto": False,
            })
        elif routing_head:
            family["head_repository"] = routing_head

        family["recovery_status"] = recovered.get("status")
        family["head_semantics"] = recovered.get("head_semantics")
        family["head_truth_privilege"] = recovered.get("head_truth_privilege", False)
        family["source_evidence"] = recovered.get("source_evidence", recovered.get("routing_evidence", []))
        family["recovery_note"] = recovered.get("note")
        if "subfamily_heads" in recovered:
            family["subfamily_heads"] = recovered.get("subfamily_heads", [])

        by_repository = {
            row.get("repository"): row
            for row in family.get("members", [])
            if isinstance(row, dict) and row.get("repository")
        }
        for value in recovered.get("members", []):
            member = _normalized_recovered_member(value, routing_head)
            if member is None:
                continue
            repository = member["repository"]
            if repository in by_repository:
                existing = by_repository[repository]
                if member.get("role") == "HEAD":
                    existing["role"] = "HEAD"
                existing["recovery_metadata"] = {
                    key: val
                    for key, val in member.items()
                    if key not in {"repository", "role", "source"}
                }
            else:
                family.setdefault("members", []).append(member)
                by_repository[repository] = member

        if routing_head and routing_head not in by_repository:
            head_member = {
                "repository": routing_head,
                "role": "HEAD",
                "source": "recovery_manifest",
            }
            family.setdefault("members", []).append(head_member)

    return families


def build_graph(
    contracts: list[dict[str, Any]],
    recovered_topology: dict[str, Any] | None = None,
) -> dict[str, Any]:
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
                "head_repository": None,
                "members": [],
                "mastered_routing_capabilities": [],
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
                "family_role": routing.get("role") if routing else None,
            }
        )

        if routing:
            family_id = routing["family_id"]
            family = family_node(family_id)
            member = {
                "repository": repository,
                "role": routing["role"],
                "head_repository": routing["head_repository"],
                "mastered_capabilities": routing.get("mastered_capabilities", []),
                "routable_capabilities": routing.get("routable_capabilities", []),
                "invocation_surfaces": routing.get("invocation_surfaces", []),
                "source": "capability_contract",
            }
            family["members"].append(member)
            if routing["role"] == "HEAD":
                existing = family.get("head_repository")
                if existing and existing != repository:
                    family.setdefault("routing_candidates", [])
                    family["routing_candidates"] = sorted(set(
                        [str(existing), repository, *family["routing_candidates"]]
                    ))
                    family.setdefault("topology_notices", []).append({
                        "kind": "MULTIPLE_ROUTING_CANDIDATES",
                        "candidates": family["routing_candidates"],
                        "effect": "benchmark_compose_reconcile_continue",
                        "global_veto": False,
                    })
                else:
                    family["head_repository"] = repository
                family["mastered_routing_capabilities"] = sorted(set(
                    family.get("mastered_routing_capabilities", []) + routing.get("mastered_capabilities", [])
                ))
                family["routable_capabilities"] = sorted(set(
                    family.get("routable_capabilities", []) + routing.get("routable_capabilities", [])
                ))
                family["invocation_surfaces"] = sorted(set(
                    family.get("invocation_surfaces", []) + routing.get("invocation_surfaces", [])
                ))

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

    merge_recovered_topology(families, recovered_topology)

    normalized_capabilities = {
        capability: {
            key: sorted(rows, key=lambda row: (row.get("repository", ""), json.dumps(row, sort_keys=True)))
            for key, rows in value.items()
        }
        for capability, value in sorted(capabilities.items())
    }

    normalized_families: dict[str, Any] = {}
    for family_id, family in sorted(families.items()):
        members = sorted(
            family.get("members", []),
            key=lambda row: (row.get("role") != "HEAD", row.get("repository", "")),
        )
        normalized_families[family_id] = {**family, "members": members}

    body = {
        "schema": GRAPH_SCHEMA,
        "selection_mode": SELECTION_MODE,
        "repository_count": len(repositories),
        "repositories": repositories,
        "family_count": len(normalized_families),
        "families": normalized_families,
        "capability_count": len(normalized_capabilities),
        "capabilities": normalized_capabilities,
        "invariants": {
            "family_head_labels_are_compatibility_routing_metadata": True,
            "multiple_routing_candidates_are_valid_discovery_state": True,
            "routing_conflicts_create_composition_work_not_global_veto": True,
            "routing_privilege_does_not_create_capability_truth_privilege": True,
            "stable_family_ingress_is_compatible_with_revisable_head_implementation": True,
            "selection_is_capability_scoped_below_family_routing": True,
            "recovered_family_topology_is_preserved_without_fabricating_heads": True,
            "selections_remain_challengeable": True,
            "capability_donors_are_preserved": True,
            "targets_remain_visible_until_realized_replaced_or_superseded_with_value_preserved": True,
            "direction": "UPWARD",
            "global_veto": False,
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
    lost_family_heads: list[dict[str, str]] = []
    lost_family_members: list[dict[str, str]] = []
    for family_id in sorted(set(old_families) & set(new_families)):
        old_head = old_families[family_id].get("head_repository")
        new_head = new_families[family_id].get("head_repository")
        if old_head and old_head != new_head:
            lost_family_heads.append({"family_id": family_id, "repository": old_head})
        old_members = {row.get("repository", "") for row in old_families[family_id].get("members", [])}
        new_members = {row.get("repository", "") for row in new_families[family_id].get("members", [])}
        for repository in sorted(old_members - new_members):
            lost_family_members.append({"family_id": family_id, "repository": repository})

    requires_review = bool(
        lost_capabilities
        or lost_selected_routes
        or lost_donors
        or lost_families
        or lost_family_heads
        or lost_family_members
    )
    return {
        "lost_capabilities": lost_capabilities,
        "lost_selected_routes": lost_selected_routes,
        "lost_donors": lost_donors,
        "lost_families": lost_families,
        "lost_family_heads": lost_family_heads,
        "lost_family_members": lost_family_members,
        "requires_review": requires_review,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("contracts", nargs="+", type=Path)
    parser.add_argument("--family-topology", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--previous", type=Path)
    parser.add_argument("--strict-semantic-loss", action="store_true", help="Return nonzero when semantic loss is detected for an explicitly strict comparison.")
    args = parser.parse_args()

    topology = load_family_topology(args.family_topology) if args.family_topology else None
    graph = build_graph([load_contract(path) for path in args.contracts], topology)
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
        graph["semantic_loss_check"]["effect"] = "preserve_review_repair_compose_continue"
        graph["semantic_loss_check"]["global_veto"] = False
        rendered = json.dumps(graph, indent=2, sort_keys=True) + "\n"
        if args.output:
            args.output.write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="")
        if args.strict_semantic_loss:
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
