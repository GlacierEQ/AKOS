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


def family_head_contract() -> dict:
    payload = valid_contract()
    payload["family_routing"] = {
        "family_id": "example-family",
        "role": "HEAD",
        "head_repository": "GlacierEQ/example",
        "mastered_capabilities": [
            "family-topology-discovery",
            "capability-routing",
            "multi-member-composition",
            "evidence-aggregation",
            "recovery-routing",
        ],
        "routable_capabilities": ["capability-a", "capability-b"],
        "invocation_surfaces": ["scripts/operate.py"],
        "routing_privilege": "ROUTING_COMPOSITION_ONLY",
        "capability_truth_privilege": False,
        "stable_routing_role": True,
        "head_implementation_revisable": True,
    }
    return payload


def test_valid_capability_evolution_contract_passes() -> None:
    assert validate_contract(valid_contract()) == []


def test_valid_family_head_passes() -> None:
    assert validate_contract(family_head_contract()) == []


def test_family_head_has_routing_not_truth_privilege() -> None:
    payload = family_head_contract()
    payload["family_routing"]["capability_truth_privilege"] = True
    # cfb512d kept the rejection, reworded the message: routing metadata is
    # non-sovereign, so a truth-privilege claim is still refused.
    assert "family routing may not create capability truth privilege" in validate_contract(payload)


def test_family_head_does_not_require_composition_mastery() -> None:
    # cfb512d: HEAD labels are compatibility metadata only; no mandatory
    # capability bundle is required. A head missing one mastered capability
    # is valid composition/discovery state, not a contract violation.
    payload = family_head_contract()
    payload["family_routing"]["mastered_capabilities"].remove("multi-member-composition")
    assert validate_contract(payload) == []


def test_family_head_label_does_not_require_self_designation() -> None:
    # cfb512d: HEAD labels do not require self-designation. A head naming a
    # different repository is valid routing metadata, reconciled by the
    # estate graph rather than rejected by the validator.
    payload = family_head_contract()
    payload["family_routing"]["head_repository"] = "GlacierEQ/other"
    assert validate_contract(payload) == []


def test_non_head_label_may_name_itself_as_routing_head() -> None:
    # cfb512d: role labels are compatibility metadata only and do not enforce
    # self-designation rules. Multiple routing candidates are valid
    # composition/discovery state, reconciled by the estate graph.
    payload = family_head_contract()
    payload["family_routing"]["role"] = "SPECIALIST"
    assert validate_contract(payload) == []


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


def test_retired_freeze_contract_string_is_not_rejected() -> None:
    # cfb512d removed the retired-token / retired-contract string scan from
    # the validator: legacy contract strings are compatibility data, not a
    # rejection trigger. Only a `governance_authority` key is still refused.
    payload = valid_contract()
    payload["apex"]["contract"] = "governance/projection_non_interference.v1.json"
    assert validate_contract(payload) == []


def test_selected_capability_requires_evidence_and_implementation_refs() -> None:
    payload = valid_contract()
    payload["selection"]["capabilities"][0]["evidence_refs"] = []
    errors = validate_contract(payload)
    assert any("evidence_refs must contain references" in error for error in errors)
