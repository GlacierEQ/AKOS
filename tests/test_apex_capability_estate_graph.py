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


def test_builder_aggregates_capabilities_across_repositories() -> None:
    graph = builder_module.build_graph([
        contract("GlacierEQ/a", "capability-a", "shared-mechanism"),
        contract("GlacierEQ/b", "capability-b", "shared-mechanism"),
    ])
    assert graph["repository_count"] == 2
    assert graph["selection_mode"] == "CURRENT_BEST_REVISABLE"
    assert graph["capabilities"]["capability-a"]["selections"][0]["repository"] == "GlacierEQ/a"
    assert {row["repository"] for row in graph["capabilities"]["shared-mechanism"]["donors"]} == {
        "GlacierEQ/a", "GlacierEQ/b"
    }
    assert len(graph["graph_sha256"]) == 64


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
        "requires_review": False,
    }
