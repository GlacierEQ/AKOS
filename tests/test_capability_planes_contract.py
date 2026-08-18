from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(relative: str) -> dict:
    return json.loads((ROOT / relative).read_text(encoding="utf-8"))


def test_capability_planes_reinterpret_legacy_truth_ladder_as_evidence_lifecycle() -> None:
    payload = load("manifests/runtime/AKOS_CAPABILITY_PLANES.json")
    assert payload["legacy_compatibility"]["reinterpretation"] == (
        "connection_and_evidence_lifecycle_only"
    )
    assert payload["legacy_compatibility"]["must_not_mean"] == (
        "complete_description_of_capability_or_product_state"
    )
    assert payload["evolution"]["verification_is_checkpoint_not_ceiling"] is True
    assert payload["evolution"]["verified_checkpoint_is_preserved_when_advancing"] is True


def test_operational_maturity_contract_marks_truth_ladder_as_legacy_semantics() -> None:
    payload = load("manifests/runtime/AKOS_OPERATIONAL_MATURITY.json")
    semantics = payload["capability_truth_ladder_semantics"]
    assert payload["version"] == "0.2.0"
    assert semantics["status"] == "legacy_name"
    assert semantics["meaning"] == "connection_and_evidence_lifecycle_only"
    assert "apex_logic_capability_identity" in semantics["not_authority_for"]
    assert "target_architecture" in semantics["not_authority_for"]
    assert payload["verification_rule"] == (
        "verification is a preserved evidence checkpoint, not a product or innovation ceiling"
    )


def test_nervous_system_binds_projection_non_interference_as_apex_logic_governance() -> None:
    payload = load("governance/glaciereq.nervous-system.v1.json")
    projection = payload["projection_governance"]
    assert payload["version"] == "1.2.0"
    assert projection["apex_logic_contract"] == (
        "GlacierEQ/AKOS/governance/projection_non_interference.v1.json"
    )
    assert projection["forbid_projection_to_source_promotion"] is True
    assert projection["forbid_verified_subset_as_apex_logic_replacement"] is True
    assert projection["preserve_unverified_target_architecture"] is True
    assert projection["preserve_experimental_implementation"] is True


def test_non_source_repair_classes_are_source_immutable_in_machine_contract() -> None:
    contract = load("governance/projection_non_interference.v1.json")
    repairs = contract["repair_classes"]
    assert repairs["source_defect"]["apex_logic_source_mutation_allowed"] is True
    for repair_class in (
        "proof_defect",
        "projection_defect",
        "metadata_defect",
        "authority_defect",
    ):
        assert repairs[repair_class]["apex_logic_source_mutation_allowed"] is False
