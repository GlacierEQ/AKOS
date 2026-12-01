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


def test_active_machine_surfaces_cannot_reintroduce_retired_authority_semantics() -> None:
    excellence = json.loads(read("machine/excellence-state.json"))
    assert excellence["project_direction_authority"] == "OPERATOR"
    assert excellence["machine_state_creates_project_authority"] is False
    assert "AUTHORITY_BOUND" not in excellence["gates"]
    assert "APEX_LOGIC_POSITION_RESOLVED" not in excellence["gates"]
    assert excellence["gate_policy"]["promotion_ladder_forbidden"] is True
    assert "estate_role_resolved" not in excellence["evolution_cursor"]

    planes = json.loads(read("manifests/runtime/AKOS_CAPABILITY_PLANES.json"))
    assert planes["project_direction_authority"] == "OPERATOR"
    assert planes["plane_authority_semantics"] == "typed_data_provenance_and_runtime_responsibility_only"
    assert planes["repair_policy"]["source_mutation_requires_operator_delegated_scope"] is True
    assert planes["repair_policy"]["repair_policy_creates_project_authority"] is False

    echo = json.loads(read("manifests/runtime/AKOS_ECHO_PAIRED_SYSTEM.json"))
    assert echo["project_direction_authority"] == "OPERATOR"
    assert echo["machine_project_direction_authority"] is False
    assert echo["peer_relation"] == "AKOS_AND_ECHO_ARE_PEERS"
    assert echo["pillar"]["role"] == "architecture_execution_support_and_evidence"
    assert "self_evolution_requires_akos_authority" not in echo["invariants"]
    assert "self_evolution_requires_operator_delegated_scope" in echo["invariants"]

    strand = json.loads(read("manifests/runtime/AKOS_MASTER_STRAND.json"))
    assert strand["project_direction_authority"] == "OPERATOR"
    assert strand["machine_asset_disposition_authority"] is False
    assert strand["provider_ref_deletion_authorized_by_manifest"] is False
    assert "delete_old_ref" not in strand["branch_extinction_sequence"]
    assert "align_old_ref_to_apex_logic_head" not in strand["branch_extinction_sequence"]
    assert "every owned repository and non-default ref has a disposition" not in strand["truth_boundary"]

    recovery = json.loads(read("manifests/runtime/AKOS_PROJECTION_CONTAMINATION_RECOVERY.json"))
    scope = recovery["operator_scope"]
    assert scope["project_direction_authority"] == "OPERATOR"
    assert scope["machine_selection_creates_replacement_authority"] is False
    assert scope["cross_repository_mutation_requires_operator_delegated_scope"] is True
    assert "operator-delegated scope" in recovery["change_policy"]["ARCHITECTURE_UPGRADE"]
    assert "operator-delegated scope" in recovery["change_policy"]["SELECTION_DEFECT"]

    topology = json.loads(read("manifests/runtime/AKOS_SYSTEM_TOPOLOGY.json"))
    assert topology["project_direction_authority"] == "OPERATOR"
    assert topology["topology_creates_project_authority"] is False
    assert topology["authoritative_for_semantics"] == "routing_preference_and_current_technical_responsibility_only"
    assert topology["locked_routes_semantics"] == "observed_preferred_routes_not_project_vetoes"
    for route in topology["locked_routes"]:
        assert route["project_veto"] is False
        assert "does not govern project direction" in route["rule"]

    casebrain = json.loads(read("manifests/runtime/CASEBRAIN_CONNECTOR_ORCHESTRATION.json"))
    assert casebrain["project_direction_authority"] == "OPERATOR"
    assert casebrain["controller"]["role"] == "technical_orchestration_support"
    assert casebrain["controller"]["controller_creates_project_authority"] is False
    assert casebrain["connectors"]["github"]["role"] == "engineering_source"
    assert casebrain["connectors"]["supabase"]["role"] == "operational_data_store"
    assert "primary operational truth" not in casebrain["connectors"]["supabase"]["primary_project"]["selection_basis"]

    historical = json.loads(read("audits/akos_mutiny_judgments.d/C07_machine_runtime.json"))
    assert historical["historical_snapshot"] is True
    assert historical["current_state_source_of_truth"] is False
    assert historical["superseded_by"] == "audits/akos_mutiny_judgments.d/C09_machine_runtime_remediation_20261006.json"


def test_casebrain_connector_registry_uses_typed_roles_not_project_authority() -> None:
    registry = json.loads(read("config/casebrain-connectors.json"))
    assert registry["project_direction_authority"] == "OPERATOR"
    assert registry["connector_authority_semantics"] == "technical_data_responsibility_only"
    assert registry["connectors"]["github"]["role"] == "engineering_source"
    assert registry["connectors"]["supabase"]["role"] == "operational_data_store"
    assert "authority" not in registry["connectors"]["github"]
    assert "authority" not in registry["connectors"]["supabase"]
    assert registry["global_invariants"]["connector_roles_create_project_authority"] is False


def test_historical_casebrain_target_selection_cannot_be_read_as_current_authority() -> None:
    ledger = read("ledger/2026-07-15_CASEBRAIN_VERIFIED_TARGET_SELECTION.md")
    assert "Historical selection record" in ledger
    assert "does not establish current project-direction authority" in ledger
    assert "Current machine-readable connector roles are defined by" in ledger


def test_master_strand_spec_preserves_parallel_value_and_never_authorizes_ref_deletion() -> None:
    spec = read("specs/AKOS-GIT-001_MASTER_STRAND.md")
    lowered = spec.casefold()
    assert "project-direction authority:** `operator`" in lowered
    assert "coexist" in lowered
    assert "compose" in lowered
    assert "no fifth state exists" not in lowered
    assert "controlled branch extinction sequence" not in lowered
    assert "delete old ref" not in lowered
    assert "provider ref deletion is a separate exact-target operation" in lowered
    assert "does not require organization-wide branch extinction" in lowered


def test_historical_ledgers_are_bound_as_provenance_not_current_authority() -> None:
    for path in (
        "ledger/2026-07-24_MASTER_STRAND_CONSOLIDATION.md",
        "ledger/2026-07-15_CASEBRAIN_AKOS_ORCHESTRATION.md",
        "ledger/2026-07-30_ECHO_ONE_PASS_BIRTH_RECEIPT.md",
    ):
        text = read(path)
        assert "Historical record" in text
        assert "does not establish current project-direction authority" in text
