from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools" / "validate_apex_capability_evolution.py"
spec = importlib.util.spec_from_file_location("apex_capability_validator", MODULE_PATH)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
validate_contract = module.validate_contract


def valid_contract() -> dict:
    return {
        "schema": "glaciereq.repository-capability-evolution.v2",
        "repository": "GlacierEQ/example",
        "apex": {
            "contract": "GlacierEQ/AKOS/governance/apex_projection_evolution.v2.json@main",
            "selection_mode": "CURRENT_BEST_REVISABLE",
            "operator_objective_precedence": True,
            "capability_donor_preservation": True,
        },
        "intent": {
            "identity": "example engineering laboratory",
            "original_intent": ["do useful work"],
        },
        "implementation": {
            "status": "FUNCTIONAL",
            "implemented_capabilities": ["capability-a"],
            "source_paths": ["src/example.py"],
        },
        "evidence": {
            "evidence_token": "EXAMPLE_PROOF",
            "verified_capability": "capability-a",
            "verified_checkpoint_head": "abc123",
            "proof_receipts": [],
        },
        "selection": {
            "mode": "CURRENT_BEST_REVISABLE",
            "challengeable": True,
            "capabilities": [
                {
                    "capability": "capability-a",
                    "implementation_refs": ["src/example.py"],
                    "evidence_refs": ["EXAMPLE_PROOF"],
                    "reason": "best verified current route",
                }
            ],
            "fitness_dimensions": [
                "correctness",
                "capability_depth",
                "evidence_strength",
                "interoperability",
                "performance",
                "reliability",
                "maintainability",
                "human_legibility",
                "recency_relevance",
                "innovation_leverage",
                "composition_value",
                "recovery_cost",
            ],
            "reevaluate_on": ["challenger gains stronger evidence"],
        },
        "challengers": [],
        "capability_donors": [],
        "projection": {
            "public_claim_ceiling": "verified example capability",
            "projection_may_overwrite_intent_or_target": False,
            "nonclaims": [],
        },
        "target": {
            "status": "ACTIVE_FRONTIER",
            "items": [],
            "rule": "targets survive until realized, replaced, or explicitly retired",
        },
        "lineage": {
            "verified_checkpoints": ["abc123"],
            "migration": {"from": "prior control model", "status": "complete"},
            "recovery_rule": "preserve unique mechanisms and verified checkpoints",
        },
    }


def test_valid_capability_evolution_contract_passes() -> None:
    assert validate_contract(valid_contract()) == []


def test_non_challengeable_selection_fails() -> None:
    payload = valid_contract()
    payload["selection"]["challengeable"] = False
    assert "current selection must remain challengeable" in validate_contract(payload)


def test_missing_donor_preservation_fails() -> None:
    payload = valid_contract()
    payload["apex"]["capability_donor_preservation"] = False
    assert "capability_donor_preservation must be true" in validate_contract(payload)


def test_projection_cannot_overwrite_intent_or_target() -> None:
    payload = valid_contract()
    payload["projection"]["projection_may_overwrite_intent_or_target"] = True
    assert "projection may not overwrite intent or target" in validate_contract(payload)


def test_retired_freeze_contract_is_rejected() -> None:
    payload = valid_contract()
    payload["apex"]["contract"] = "governance/projection_non_interference.v1.json"
    errors = validate_contract(payload)
    assert any("retired freeze contract" in error for error in errors)


def test_selected_capability_requires_evidence_and_implementation_refs() -> None:
    payload = valid_contract()
    payload["selection"]["capabilities"][0]["evidence_refs"] = []
    errors = validate_contract(payload)
    assert any("evidence_refs must contain references" in error for error in errors)
