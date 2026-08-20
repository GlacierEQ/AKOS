from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = ROOT / "tools" / "validate_apex_capability_evolution.py"
BUILDER = ROOT / "tools" / "build_apex_capability_estate_graph.py"

validator_spec = importlib.util.spec_from_file_location("validate_apex_capability_evolution", VALIDATOR)
assert validator_spec and validator_spec.loader
validator_module = importlib.util.module_from_spec(validator_spec)
validator_spec.loader.exec_module(validator_module)

import sys
sys.modules["validate_apex_capability_evolution"] = validator_module
builder_spec = importlib.util.spec_from_file_location("build_apex_capability_estate_graph", BUILDER)
assert builder_spec and builder_spec.loader
builder_module = importlib.util.module_from_spec(builder_spec)
builder_spec.loader.exec_module(builder_module)


def contract(repository: str, capability: str, donor_value: str) -> dict:
    return {
        "schema": "glaciereq.repository-capability-evolution.v2",
        "repository": repository,
        "apex": {
            "contract": "GlacierEQ/AKOS/governance/apex_projection_evolution.v2.json@main",
            "selection_mode": "CURRENT_BEST_REVISABLE",
            "operator_objective_precedence": True,
            "capability_donor_preservation": True,
        },
        "intent": {"identity": "test laboratory", "original_intent": ["test intent"]},
        "implementation": {
            "status": "FUNCTIONAL",
            "implemented_capabilities": [capability],
            "source_paths": ["src/main.py"],
        },
        "evidence": {
            "evidence_token": "TEST_PROOF",
            "verified_capability": capability,
            "verified_checkpoint_head": "abc123",
            "proof_receipts": [],
        },
        "selection": {
            "mode": "CURRENT_BEST_REVISABLE",
            "challengeable": True,
            "capabilities": [{
                "capability": capability,
                "implementation_refs": ["src/main.py"],
                "evidence_refs": ["TEST_PROOF"],
                "reason": "verified current route",
            }],
            "fitness_dimensions": [
                "correctness", "capability_depth", "evidence_strength", "interoperability",
                "performance", "reliability", "maintainability", "human_legibility",
                "recency_relevance", "innovation_leverage", "composition_value", "recovery_cost",
            ],
            "reevaluate_on": ["stronger challenger"],
        },
        "challengers": [],
        "capability_donors": [{"source": "src/donor.py", "unique_value": [donor_value], "preserve": True}],
        "projection": {"public_claim_ceiling": capability, "projection_may_overwrite_intent_or_target": False},
        "target": {"status": "ACTIVE_FRONTIER", "items": [], "rule": "preserve targets"},
        "lineage": {"verified_checkpoints": ["abc123"], "migration": {}, "recovery_rule": "preserve gains"},
    }


def with_family(payload: dict, family_id: str, role: str, head: str) -> dict:
    payload = dict(payload)
    payload["family_routing"] = {
        "family_id": family_id,
        "role": role,
        "head_repository": head,
        "mastered_capabilities": [
            "family-topology-discovery",
            "capability-routing",
            "multi-member-composition",
            "evidence-aggregation",
            "recovery-routing",
        ] if role == "HEAD" else [payload["selection"]["capabilities"][0]["capability"]],
        "routable_capabilities": [payload["selection"]["capabilities"][0]["capability"]],
        "invocation_surfaces": ["scripts/operate.py"],
        "routing_privilege": "ROUTING_COMPOSITION_ONLY",
        "capability_truth_privilege": False,
        "stable_routing_role": role == "HEAD",
        "head_implementation_revisable": True,
    }
    return payload


def test_builder_aggregates_capabilities_across_repositories() -> None:
    graph = builder_module.build_graph([
        contract("GlacierEQ/a", "capability-a", "shared-mechanism"),
        contract("GlacierEQ/b", "capability-b", "shared-mechanism"),
    ])
    assert graph["schema"] == "glaciereq.apex-capability-estate-graph.v2"
    assert graph["repository_count"] == 2
    assert graph["selection_mode"] == "CURRENT_BEST_REVISABLE"
    assert graph["capabilities"]["capability-a"]["selections"][0]["repository"] == "GlacierEQ/a"
    assert {row["repository"] for row in graph["capabilities"]["shared-mechanism"]["donors"]} == {
        "GlacierEQ/a", "GlacierEQ/b"
    }
    assert len(graph["graph_sha256"]) == 64


def test_builder_preserves_family_head_and_specialist_topology() -> None:
    head = with_family(contract("GlacierEQ/head", "family-orchestration", "router"), "alpha", "HEAD", "GlacierEQ/head")
    specialist = with_family(contract("GlacierEQ/specialist", "special-capability", "special-donor"), "alpha", "SPECIALIST", "GlacierEQ/head")
    graph = builder_module.build_graph([head, specialist])
    family = graph["families"]["alpha"]
    assert graph["family_count"] == 1
    assert family["head_repository"] == "GlacierEQ/head"
    assert [row["repository"] for row in family["members"]] == ["GlacierEQ/head", "GlacierEQ/specialist"]
    assert graph["invariants"]["routing_privilege_does_not_create_capability_truth_privilege"] is True
    assert graph["invariants"]["selection_is_capability_scoped_below_family_routing"] is True


def test_semantic_loss_guard_detects_lost_capability_and_donor() -> None:
    previous = builder_module.build_graph([
        contract("GlacierEQ/a", "capability-a", "unique-donor"),
        contract("GlacierEQ/b", "capability-b", "other-donor"),
    ])
    current = builder_module.build_graph([
        contract("GlacierEQ/b", "capability-b", "other-donor"),
    ])
    report = builder_module.compare_graphs(previous, current)
    assert "capability-a" in report["lost_capabilities"]
    assert report["requires_review"] is True


def test_semantic_loss_guard_detects_lost_family_head() -> None:
    head = with_family(contract("GlacierEQ/head", "family-orchestration", "router"), "alpha", "HEAD", "GlacierEQ/head")
    specialist = with_family(contract("GlacierEQ/specialist", "special-capability", "special-donor"), "alpha", "SPECIALIST", "GlacierEQ/head")
    previous = builder_module.build_graph([head, specialist])
    current = builder_module.build_graph([specialist])
    report = builder_module.compare_graphs(previous, current)
    assert {"family_id": "alpha", "repository": "GlacierEQ/head"} in report["lost_family_heads"]
    assert report["requires_review"] is True


def test_semantic_loss_guard_accepts_additive_evolution() -> None:
    previous = builder_module.build_graph([
        contract("GlacierEQ/a", "capability-a", "shared-donor"),
    ])
    current = builder_module.build_graph([
        contract("GlacierEQ/a", "capability-a", "shared-donor"),
        contract("GlacierEQ/b", "capability-b", "new-donor"),
    ])
    report = builder_module.compare_graphs(previous, current)
    assert report == {
        "lost_capabilities": [],
        "lost_selected_routes": [],
        "lost_donors": [],
        "lost_families": [],
        "lost_family_heads": [],
        "lost_family_members": [],
        "requires_review": False,
    }
