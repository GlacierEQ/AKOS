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
    assert authority["machine_project_direction_authority"] is False
    assert authority["akos_role"] == "ARCHITECTURE_EXECUTION_SUPPORT"
    assert "CONTROL_DEMONSTRATION_FRAME" in authority["historical_role_aliases"]


def test_manifest_describes_framework_support_not_cross_repo_sovereignty() -> None:
    manifest = read("AKOS_MANIFEST.yaml")
    assert "project_direction_authority: OPERATOR" in manifest
    # bef7f28 recalibrated AKOS from execution support to framework +
    # optional reference implementation; the role value changed with it.
    assert "akos_role: architecture_framework_and_optional_reference_implementation" in manifest
    assert "machine_project_direction_authority: false" in manifest
    assert "selection_never_becomes_sovereignty" in manifest
    assert "topology_never_becomes_authority" in manifest
    assert "receipts_never_become_project_direction" in manifest
    assert "technical_permissions_never_become_project_direction" in manifest
    assert "persisted_contracts_never_become_project_direction" in manifest
    assert "\n  governs:" not in manifest
    assert "relation: GOVERNS" not in manifest
    assert "owns identities, repository roles, lifecycle state" not in manifest


def test_current_state_explicitly_invalidates_governance_root_model() -> None:
    state = read("CURRENT_STATE.md")
    assert "AKOS is not a governance root over other repositories" in state
    assert "selection is not ownership" in state
    assert '"topology_grants_authority": false' in state
    assert '"receipt_grants_project_authority": false' in state
    assert '"technical_permission_grants_project_authority": false' in state
    assert '"persisted_contract_grants_project_authority": false' in state
    assert '"machine_project_direction_authority": false' in state


def test_echo_is_peer_not_akos_subordinate() -> None:
    adr = read("adr/ADR-0012_ECHO_STANDALONE_GOVERNED_PRODUCT.md")
    federation = read("contracts/AKOS-FEDERATION-CONTRACT-001.md")
    echo_contract = read("contracts/AKOS-ECHO-001_INTEGRATION_CONTRACT.md")

    assert "Standalone Peer Product" in adr
    assert "Neither repository governs the other" in adr
    assert "ECHO | Frontier continuity and product runtime | Not governed by AKOS" in federation
    assert "Project direction belongs to the Operator" in federation

    assert "Peer Compatibility Contract" in echo_contract
    assert "Project-direction authority:** `OPERATOR`" in echo_contract
    assert "Neither repository owns, governs, promotes, retires, completes, ranks, or assigns the lifecycle of the other" in echo_contract
    assert "technical_permission" in echo_contract
    assert "unknown` is intentionally not converted to `false`" in echo_contract
    assert "**Governor:**" not in echo_contract
    assert "**Governed product:**" not in echo_contract
    assert "### AKOS owns" not in echo_contract
    assert "AKOS must not promote ECHO" not in echo_contract


def test_agent_contract_cannot_launder_authority_through_permissions_or_persistence() -> None:
    contract = read("contracts/AKOS-AGENT-CONTRACT-001.md")
    lowered = contract.casefold()
    assert "connected-system permissions and repository permissions are **technical capability boundaries**" in lowered
    assert "never creates new project authority" in lowered
    assert "do not originate project authority" in lowered
    assert "not universal cross-repository gates" in lowered
    assert "repository authority" not in lowered
    assert "active akos contracts form standing delegated authority" not in lowered


def test_governance_describes_execution_without_originating_authority() -> None:
    # baa8fa8 rewrote GOVERNANCE.md as a framework charter; the old sentences
    # are gone. The same design intent is now stated in the charter's own
    # words: AKOS supports decisions, never outranks them, and no record
    # creates project authority merely by existing.
    governance = read("GOVERNANCE.md")
    assert "It is a framework charter, not a superior governance authority" in governance
    assert (
        "It does not govern Casey, appoint authorities, issue legal decisions,"
        " or control peer repositories" in governance
    )
    assert "AKOS supports those decisions; it does not outrank them" in governance
    assert "cannot create project authority merely by existing" in governance
    assert "convert technical access into permission or direction" in governance
    assert "act as an enforcement layer over people or peer repositories" in governance
    assert "they are not a universal enforcement mechanism" in governance
    assert "replace human, legal, product, or repository authority" in governance


def test_operator_protocol_is_reference_not_cross_repo_governance() -> None:
    protocol = read("OPERATOR_AUTHORITY_AND_PROOF_PROTOCOL.md")
    lowered = protocol.casefold()
    assert "It is not a cross-repository governance grant" in protocol
    assert "does not bind a peer repository by itself" in protocol
    assert "Technical permissions answer whether the system **can** perform the operation" in protocol
    assert "AKOS does not create that delegation by writing or persisting this protocol" in protocol
    assert "not a universal AKOS permission gate imposed on peer repositories" in protocol
    assert "akos is not a cross-repository governance root" in lowered
    assert "every agent, model, worker, connector, or projection governed by them" not in lowered


def test_promotion_proof_is_cryptographic_evidence_not_project_authority() -> None:
    module = read("src/promotion_authority.py")
    placeholder = json.loads(read("machine/promotion_authority.json"))
    lowered = module.casefold()
    assert "not project authority" in lowered
    assert "success proves the binding only" in lowered
    assert placeholder["status"] == "UNBOUND_FIXTURE"
    assert placeholder["project_direction_authority"] is False
    assert placeholder["repository_lifecycle_authority"] is False
    assert placeholder["cross_repository_promotion_authority"] is False
    assert "hmac_grant" not in placeholder


def test_visibility_policy_cannot_dispose_of_repositories() -> None:
    policy = read("REPOS.md")
    assert "Project-direction authority:** OPERATOR" in policy
    assert "inventory != authority" in policy
    assert "technical_permission != project_direction" in policy
    assert "visibility_readiness != visibility_authorization" in policy
    assert "no akos score, registry row, pipeline state, or agent ranking may make" in policy.casefold()


def test_azop_execution_mode_adapts_to_real_repository_constraints() -> None:
    specification = read("SPECIFICATION.md")
    assert "not a mandatory repository workflow" in specification
    assert "direct-to-main" in specification
    assert "protected pull request" in specification
    assert "isolated branch/worktree" in specification
    assert "No mode is mandatory merely because AZOP names it" in specification


def test_non_destructive_execution_separates_intent_and_technical_permission() -> None:
    contract = read("contracts/AKOS-NONDESTRUCTIVE-AUTOAPPLY-001.md")
    assert "Technical permission is not project-direction authority" in contract
    assert "repository policy constrains *how*" in contract.casefold()
    assert "does not gain authority to redefine *what*" in contract
    assert "receipt proves only the event and scope" in contract.casefold()


def test_casebrain_federation_uses_capabilities_not_distributed_sovereignty() -> None:
    guide = read("docs/federation/CASEBRAIN_POWERUP_FEDERATION.md")
    assert "Project direction belongs to the Operator" in guide
    assert "No numbered position establishes hierarchy" in guide
    assert "Does not govern peer repositories" in guide
    assert "operational metadata" in guide


def test_repaired_judgments_preserve_history_without_permanent_conviction() -> None:
    shard = json.loads(read("audits/akos_mutiny_judgments.d/C06_root_contracts.json"))
    repaired = {
        "AKOS_MANIFEST.yaml",
        "CURRENT_STATE.md",
        "REPOS.md",
        "SPECIFICATION.md",
        "contracts/AKOS-NONDESTRUCTIVE-AUTOAPPLY-001.md",
        "contracts/AKOS-FEDERATION-CONTRACT-001.md",
        "adr/ADR-0012_ECHO_STANDALONE_GOVERNED_PRODUCT.md",
        "docs/federation/CASEBRAIN_POWERUP_FEDERATION.md",
    }
    for path in repaired:
        row = shard["judgments"][path]
        assert row["status"] == "REPAIRED_CURRENT_MAIN"
        assert row["risk_score"] < 10
        assert row["mutiny_classes"] == []
        assert row["original_source_blob"]
        assert row["original_mutiny_classes"]


def test_protection_scope_does_not_turn_into_a_new_execution_gate() -> None:
    manifest = read("AKOS_MANIFEST.yaml")
    # bef7f28 reworded the validator scope from execution-record truthfulness
    # to local implementation-record quality; the scope still excludes
    # project permission.
    assert "validator_scope: local_implementation_record_quality_not_project_permission" in manifest
    assert "governance_may_block_safe_authorized_progress_for_process_only: false" in manifest
