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
        "selection_mode": "CURRENT_BEST_REVISABLE",
        "family_routing": {
            "enabled": True,
            "head_role": "ROUTING_COMPOSITION_MASTER",
            "capability_truth_privilege_from_head_role": False,
        },
        "required_checkpoint_fields": [
            "objective",
            "priority",
            "completed_changes",
            "verified_receipts",
            "source_heads",
            "family_topology_changes",
            "capability_gains",
            "capability_preserved",
            "remaining_failures",
            "new_discoveries",
            "next_ranked_actions",
            "restart_cursor",
        ],
        "restart_cursor": {"next_action_id": "recover-family-topology"},
    }


def checkpoint() -> dict:
    return {
        "objective": "advance the estate",
        "priority": "P1",
        "completed_changes": ["updated routing graph"],
        "verified_receipts": [{"kind": "git", "reference": "abc123"}],
        "source_heads": [{"repository": "GlacierEQ/example", "sha": "abc123"}],
        "family_topology_changes": [],
        "capability_gains": ["family routing"],
        "capability_preserved": ["specialist implementation"],
        "remaining_failures": [],
        "new_discoveries": [],
        "next_ranked_actions": ["compose specialists"],
        "restart_cursor": "compose-specialists",
    }


def test_valid_checkpoint_builds_deterministic_receipt() -> None:
    first = module.build_checkpoint(checkpoint(), campaign())
    second = module.build_checkpoint(checkpoint(), campaign())
    assert first == second
    assert first["schema"] == "glaciereq.apex-progress-checkpoint.v1"
    assert len(first["checkpoint_sha256"]) == 64


def test_completed_change_without_source_head_fails() -> None:
    payload = checkpoint()
    payload["source_heads"] = []
    errors = module.validate_checkpoint(payload, campaign())
    assert "completed changes require source_heads for provenance" in errors


def test_family_head_cannot_gain_truth_privilege() -> None:
    cfg = campaign()
    cfg["family_routing"]["capability_truth_privilege_from_head_role"] = True
    errors = module.validate_checkpoint(checkpoint(), cfg)
    assert "family head routing role may not create capability truth privilege" in errors


def test_verified_receipt_requires_reference() -> None:
    payload = checkpoint()
    payload["verified_receipts"] = [{"kind": "github_actions"}]
    errors = module.validate_checkpoint(payload, campaign())
    assert "verified_receipts[0] requires kind and reference" in errors


def test_restart_cursor_is_mandatory() -> None:
    payload = checkpoint()
    payload["restart_cursor"] = ""
    errors = module.validate_checkpoint(payload, campaign())
    assert "restart_cursor must be a non-empty string" in errors
