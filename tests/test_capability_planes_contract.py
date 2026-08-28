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


def test_nervous_system_v2_makes_all_routes_revisable_and_operator_objective_first() -> None:
    payload = load("governance/glaciereq.nervous-system.v2.json")
    apex = payload["apex_logic"]
    assert payload["version"].startswith("2.")
    assert apex["selection_mode"] == "CURRENT_BEST_REVISABLE"
    assert apex["challengeable"] is True
    assert apex["capability_donor_preservation"] is True
    assert apex["operator_objective_precedence"] is True
    assert all(node["challengeable"] is True for node in payload["nodes"].values())


def test_apex_projection_evolution_allows_proactive_upgrade_without_defect_gate() -> None:
    contract = load("governance/apex_projection_evolution.v2.json")
    changes = contract["change_classes"]
    assert contract["selection_mode"] == "CURRENT_BEST_REVISABLE"
    assert contract["operator_objective_precedence"] is True
    assert changes["implementation_upgrade"]["mutation_allowed"] is True
    assert changes["architecture_upgrade"]["mutation_allowed"] is True
    assert changes["selection_defect"]["mutation_allowed"] is True
    assert "current_selection_remains_challengeable" in contract["required_invariants"]
    assert (
        "freeze_a_working_implementation_only_because_it_was_selected_earlier"
        in contract["forbidden_transforms"]
    )
