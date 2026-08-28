from __future__ import annotations

import json
from pathlib import Path

import pytest

from operational_cognition.projection import (
    CapabilityPlanes,
    ChangeClass,
    assert_apex_evolution,
    classify_change,
)

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "governance" / "apex_projection_evolution.v2.json"


def planes() -> CapabilityPlanes:
    return CapabilityPlanes(
        apex_logic_claims=frozenset({"core", "experimental", "integration-design"}),
        implemented_claims=frozenset({"core", "experimental"}),
        verified_claims=frozenset({"core"}),
        projected_claims=frozenset({"core"}),
        target_claims=frozenset({"integration-design", "hardware-path"}),
        selected_claims=frozenset({"core"}),
        challenger_claims=frozenset({"experimental", "integration-design"}),
        capability_donor_claims=frozenset({"experimental"}),
    )


def test_machine_contract_preserves_rich_state_without_freezing_implementation() -> None:
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    invariants = set(contract["required_invariants"])
    assert contract["selection_mode"] == "CURRENT_BEST_REVISABLE"
    assert contract["operator_objective_precedence"] is True
    assert contract["capability_donor_preservation"] is True
    assert "current_selection_remains_challengeable" in invariants
    assert (
        "implementation_may_change_for_verified_improvement_without_first_proving_a_defect"
        in invariants
    )
    assert contract["projection_rule"]["projection_may_silently_overwrite_implementation"] is False
    assert contract["projection_rule"]["projection_may_force_implementation_narrowing"] is False


def test_capability_planes_copy_mutable_inputs_into_immutable_state() -> None:
    apex_logic = {"core", "experimental"}
    implemented = {"core"}
    verified = {"core"}
    projected = {"core"}
    target = {"future"}
    selected = {"core"}
    record = CapabilityPlanes(
        apex_logic_claims=apex_logic,
        implemented_claims=implemented,
        verified_claims=verified,
        projected_claims=projected,
        target_claims=target,
        selected_claims=selected,
    )
    apex_logic.add("contamination")
    implemented.clear()
    target.clear()
    selected.clear()
    assert record.apex_logic_claims == frozenset({"core", "experimental"})
    assert record.implemented_claims == frozenset({"core"})
    assert record.target_claims == frozenset({"future"})
    assert record.selected_claims == frozenset({"core"})


def test_projection_can_narrow_without_narrowing_capability() -> None:
    before = planes()
    after = before.with_projection(frozenset())
    assert_apex_evolution(before, after, change_class=ChangeClass.PROJECTION_DEFECT)
    assert after.apex_logic_claims == before.apex_logic_claims
    assert after.implemented_claims == before.implemented_claims
    assert after.target_claims == before.target_claims


def test_proof_regression_can_demote_claims_without_erasing_implementation() -> None:
    before = planes()
    after = before.with_verified(frozenset())
    assert_apex_evolution(before, after, change_class=ChangeClass.PROOF_DEFECT)
    assert after.verified_claims == frozenset()
    assert after.projected_claims == frozenset()
    assert after.implemented_claims == before.implemented_claims


def test_implementation_upgrade_does_not_require_prior_defect() -> None:
    before = planes()
    after = before.with_implementation(
        apex_logic_claims=frozenset({"core", "experimental", "integration-design", "fast-path"}),
        implemented_claims=frozenset({"core", "experimental", "fast-path"}),
        verified_claims=frozenset({"core", "fast-path"}),
    ).with_selection(
        frozenset({"fast-path"}),
        challengers=frozenset({"experimental", "integration-design"}),
        donors=frozenset({"experimental"}),
    )
    assert_apex_evolution(before, after, change_class=ChangeClass.IMPLEMENTATION_UPGRADE)
    assert "fast-path" in after.implemented_claims
    assert before.verified_claims.issubset(after.apex_logic_claims | after.target_claims)


def test_architecture_upgrade_can_advance_target_and_implementation() -> None:
    before = planes()
    after = CapabilityPlanes(
        apex_logic_claims=frozenset({"core", "mesh-v2", "hardware-path", "experimental"}),
        implemented_claims=frozenset({"core", "mesh-v2", "experimental"}),
        verified_claims=frozenset({"core", "mesh-v2"}),
        projected_claims=frozenset({"core"}),
        target_claims=frozenset({"hardware-path", "mesh-v3"}),
        selected_claims=frozenset({"mesh-v2"}),
        challenger_claims=frozenset({"mesh-v3"}),
        capability_donor_claims=before.capability_donor_claims,
    )
    assert_apex_evolution(before, after, change_class=ChangeClass.ARCHITECTURE_UPGRADE)


def test_selection_can_change_without_destroying_donors() -> None:
    before = planes()
    after = before.with_selection(
        frozenset({"experimental"}),
        challengers=frozenset({"core", "integration-design"}),
        donors=before.capability_donor_claims,
    )
    assert_apex_evolution(before, after, change_class=ChangeClass.SELECTION_DEFECT)
    assert after.selected_claims == frozenset({"experimental"})


def test_selection_change_cannot_discard_existing_donor_lineage() -> None:
    before = planes()
    after = before.with_selection(
        frozenset({"experimental"}),
        challengers=frozenset({"core", "integration-design"}),
        donors=frozenset(),
    )
    with pytest.raises(ValueError, match="discarded capability donors"):
        assert_apex_evolution(before, after, change_class=ChangeClass.SELECTION_DEFECT)


def test_projection_change_cannot_rewrite_richer_capability_state() -> None:
    before = planes()
    after = CapabilityPlanes(
        apex_logic_claims=frozenset({"core"}),
        implemented_claims=frozenset({"core"}),
        verified_claims=frozenset({"core"}),
        projected_claims=frozenset({"core"}),
        target_claims=before.target_claims,
        selected_claims=frozenset({"core"}),
        challenger_claims=frozenset(),
        capability_donor_claims=frozenset(),
    )
    with pytest.raises(ValueError, match="APEX capability state"):
        assert_apex_evolution(before, after, change_class=ChangeClass.PROJECTION_DEFECT)


def test_upgrade_must_preserve_previously_verified_capability_in_lineage() -> None:
    before = planes()
    after = CapabilityPlanes(
        apex_logic_claims=frozenset({"replacement"}),
        implemented_claims=frozenset({"replacement"}),
        verified_claims=frozenset({"replacement"}),
        projected_claims=frozenset(),
        target_claims=frozenset({"integration-design", "hardware-path"}),
        selected_claims=frozenset({"replacement"}),
        challenger_claims=frozenset(),
        capability_donor_claims=frozenset(),
    )
    with pytest.raises(ValueError, match="previously verified capability"):
        assert_apex_evolution(before, after, change_class=ChangeClass.IMPLEMENTATION_UPGRADE)


def test_every_change_class_has_explicit_mutation_and_verification_policy() -> None:
    for change_class in ChangeClass:
        directive = classify_change(change_class)
        assert directive.change_class is change_class
        assert isinstance(directive.mutate_apex_logic_source, bool)
        assert isinstance(directive.mutate_implementation, bool)
        assert isinstance(directive.mutate_target, bool)
        assert directive.requires_verification is True
