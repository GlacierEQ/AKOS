from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_machine_authority_contract_keeps_project_direction_human() -> None:
    authority = json.loads(read("governance/operator-authority.v2.json"))
    assert authority["authority_holder"] == "OPERATOR"
    assert authority["project_direction_follows_operator_intent"] is True
    assert authority["evidence_controls_factual_claims"] is True
    assert authority["akos_role"] == "CONTROL_DEMONSTRATION_FRAME"


def test_manifest_describes_execution_support_not_cross_repo_sovereignty() -> None:
    manifest = read("AKOS_MANIFEST.yaml")
    assert "project_direction_authority: OPERATOR" in manifest
    assert "akos_role: architecture_execution_support" in manifest
    assert "machine_project_direction_authority: false" in manifest
    assert "selection_never_becomes_sovereignty" in manifest
    assert "topology_never_becomes_authority" in manifest
    assert "receipts_never_become_project_direction" in manifest
    assert "\n  governs:" not in manifest
    assert "relation: GOVERNS" not in manifest
    assert "owns identities, repository roles, lifecycle state" not in manifest


def test_current_state_explicitly_invalidates_governance_root_model() -> None:
    state = read("CURRENT_STATE.md")
    assert "AKOS is not a governance root over other repositories" in state
    assert "selection is not ownership" in state
    assert '"topology_grants_authority": false' in state
    assert '"receipt_grants_project_authority": false' in state
    assert '"machine_project_direction_authority": false' in state


def test_echo_is_peer_not_akos_subordinate() -> None:
    adr = read("adr/ADR-0012_ECHO_STANDALONE_GOVERNED_PRODUCT.md")
    contract = read("contracts/AKOS-FEDERATION-CONTRACT-001.md")
    assert "Standalone Peer Product" in adr
    assert "Neither repository governs the other" in adr
    assert "ECHO | Frontier continuity and product runtime | Not governed by AKOS" in contract
    assert "Project direction belongs to the Operator" in contract


def test_protection_scope_does_not_turn_into_a_new_execution_gate() -> None:
    manifest = read("AKOS_MANIFEST.yaml")
    assert "validator_scope: execution_record_truthfulness_not_project_permission" in manifest
    assert "governance_may_block_safe_authorized_progress_for_process_only: false" in manifest
