from __future__ import annotations

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools" / "apex_progress_checkpoint.py"
spec = importlib.util.spec_from_file_location("apex_progress_checkpoint", MODULE_PATH)
assert spec and spec.loader
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def campaign() -> dict:
    return {
        "schema": "glaciereq.apex-max-progress-campaign.v1",
        "campaign_id": "test-campaign",
        "system_identity": "AKOS_GREAT_STABILIZER",
        "epistemic_contract": "specs/AKOS-GS-001_GREAT_STABILIZER_EPISTEMOLOGY.md",
        "selection_mode": "CURRENT_BEST_REVISABLE",
        "selection_semantics": "EXECUTION_ROUTING_METADATA_ONLY",
        "ambition_policy": "PRESERVE_OPERATOR_OBJECTIVE_AND_MAKE_IT_RUNNABLE",
        "family_routing": {
            "enabled": True,
            "semantics": "OBSERVE_AND_USE_DECLARED_OR_VERIFIED_ROUTING_RELATIONSHIPS_ONLY",
            "role_metadata_creates_project_hierarchy": False,
            "capability_truth_privilege_from_role": False,
            "recover_heads_from_evidence": False,
        },
        "required_checkpoint_fields": [
            "objective",
            "priority",
            "completed_changes",
            "verified_receipts",
            "source_heads",
            "observed_relationship_changes",
            "capability_gains",
            "capability_preserved",
            "contradictions",
            "uncertainties",
            "remaining_failures",
            "new_discoveries",
            "next_ranked_actions",
            "restart_cursor",
        ],
        "restart_cursor": {"next_action_id": "map-estate-epistemology"},
    }


def checkpoint() -> dict:
    return {
        "objective": "advance the estate",
        "priority": "P1",
        "completed_changes": ["updated epistemic capability graph"],
        "verified_receipts": [{"kind": "git", "reference": "abc123"}],
        "source_heads": [{"repository": "GlacierEQ/example", "sha": "abc123"}],
        "observed_relationship_changes": [],
        "capability_gains": ["epistemic routing map"],
        "capability_preserved": ["specialist implementation"],
        "contradictions": [],
        "uncertainties": [],
        "remaining_failures": [],
        "new_discoveries": [],
        "next_ranked_actions": ["compose verified providers"],
        "restart_cursor": "compose-verified-providers",
    }


def test_valid_checkpoint_builds_deterministic_receipt() -> None:
    first = module.build_checkpoint(checkpoint(), campaign())
    second = module.build_checkpoint(checkpoint(), campaign())
    assert first == second
    assert first["schema"] == "glaciereq.apex-progress-checkpoint.v1"
    assert first["system_identity"] == "AKOS_GREAT_STABILIZER"
    assert first["ambition_policy"] == "PRESERVE_OPERATOR_OBJECTIVE_AND_MAKE_IT_RUNNABLE"
    assert len(first["checkpoint_sha256"]) == 64


def test_completed_change_without_source_head_fails() -> None:
    payload = checkpoint()
    payload["source_heads"] = []
    errors = module.validate_checkpoint(payload, campaign())
    assert "completed changes require source_heads for provenance" in errors


def test_routing_metadata_cannot_create_hierarchy() -> None:
    cfg = campaign()
    cfg["family_routing"]["role_metadata_creates_project_hierarchy"] = True
    errors = module.validate_checkpoint(checkpoint(), cfg)
    assert "routing role metadata may not create project hierarchy" in errors


def test_evidence_cannot_auto_restore_head() -> None:
    cfg = campaign()
    cfg["family_routing"]["recover_heads_from_evidence"] = True
    errors = module.validate_checkpoint(checkpoint(), cfg)
    assert "evidence may not trigger automatic head restoration" in errors


def test_verified_receipt_requires_reference() -> None:
    payload = checkpoint()
    payload["verified_receipts"] = [{"kind": "github_actions"}]
    errors = module.validate_checkpoint(payload, campaign())
    assert "verified_receipts[0] requires kind and reference" in errors


def test_contradiction_requires_decisive_observation() -> None:
    payload = checkpoint()
    payload["contradictions"] = [{"proposition": "route A is current"}]
    errors = module.validate_checkpoint(payload, campaign())
    assert "contradictions[0] requires next_decisive_observation" in errors


def test_uncertainty_requires_forward_action() -> None:
    payload = checkpoint()
    payload["uncertainties"] = [{"question": "which provider is live?"}]
    errors = module.validate_checkpoint(payload, campaign())
    assert "uncertainties[0] requires next_action" in errors


def test_restart_cursor_is_mandatory() -> None:
    payload = checkpoint()
    payload["restart_cursor"] = ""
    errors = module.validate_checkpoint(payload, campaign())
    assert "restart_cursor must be a non-empty string" in errors
