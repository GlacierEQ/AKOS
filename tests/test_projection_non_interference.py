from __future__ import annotations

import json
from pathlib import Path

import pytest

from operational_cognition.projection import (
    CapabilityPlanes,
    RepairClass,
    assert_projection_non_interference,
    classify_repair,
)

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "governance" / "projection_non_interference.v1.json"


def planes() -> CapabilityPlanes:
    return CapabilityPlanes(
        apex_logic_claims=frozenset({"core", "experimental", "integration-design"}),
        implemented_claims=frozenset({"core", "experimental"}),
        verified_claims=frozenset({"core"}),
        projected_claims=frozenset({"core"}),
        target_claims=frozenset({"integration-design", "hardware-path"}),
    )


def test_machine_contract_preserves_source_and_target_state() -> None:
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    invariants = set(contract["required_invariants"])
    assert "sanitized_or_public_output_never_overwrites_the_source_it_sanitized" in invariants
    assert "verification_failure_changes_evidence_or_projection_state_not_apex_logic_identity" in invariants
    assert "unproven_target_architecture_remains_preserved_as_target_architecture" in invariants
    assert contract["projection_rule"]["projection_may_overwrite_apex_logic"] is False
    assert contract["projection_rule"]["projection_may_delete_apex_logic"] is False


def test_capability_planes_copy_mutable_inputs_into_immutable_state() -> None:
    apex_logic = {"core", "experimental"}
    implemented = {"core"}
    verified = {"core"}
    projected = {"core"}
    target = {"future"}
    record = CapabilityPlanes(
        apex_logic_claims=apex_logic,
        implemented_claims=implemented,
        verified_claims=verified,
        projected_claims=projected,
        target_claims=target,
    )
    apex_logic.add("contamination")
    implemented.clear()
    target.clear()
    assert record.apex_logic_claims == frozenset({"core", "experimental"})
    assert record.implemented_claims == frozenset({"core"})
    assert record.target_claims == frozenset({"future"})


def test_projection_can_narrow_without_narrowing_capability() -> None:
    before = planes()
    after = before.with_projection(frozenset())
    assert_projection_non_interference(
        before,
        after,
        repair_class=RepairClass.PROJECTION_DEFECT,
    )
    assert after.apex_logic_claims == before.apex_logic_claims
    assert after.implemented_claims == before.implemented_claims
    assert after.target_claims == before.target_claims


def test_proof_regression_can_demote_projection_without_erasing_implementation() -> None:
    before = planes()
    after = before.with_verified(frozenset())
    assert_projection_non_interference(
        before,
        after,
        repair_class=RepairClass.PROOF_DEFECT,
    )
    assert after.verified_claims == frozenset()
    assert after.projected_claims == frozenset()
    assert after.implemented_claims == before.implemented_claims
    assert after.target_claims == before.target_claims


def test_source_defect_can_change_source_but_must_preserve_target_architecture() -> None:
    before = planes()
    after = CapabilityPlanes(
        apex_logic_claims=frozenset({"core", "replacement"}),
        implemented_claims=frozenset({"core", "replacement"}),
        verified_claims=frozenset({"core"}),
        projected_claims=frozenset({"core"}),
        target_claims=before.target_claims,
    )
    assert_projection_non_interference(
        before,
        after,
        repair_class=RepairClass.SOURCE_DEFECT,
    )


def test_source_defect_cannot_silently_delete_target_architecture() -> None:
    before = planes()
    after = CapabilityPlanes(
        apex_logic_claims=before.apex_logic_claims,
        implemented_claims=before.implemented_claims,
        verified_claims=before.verified_claims,
        projected_claims=before.projected_claims,
        target_claims=frozenset(),
    )
    with pytest.raises(ValueError, match="repair changed protected target claims"):
        assert_projection_non_interference(
            before,
            after,
            repair_class=RepairClass.SOURCE_DEFECT,
        )


def test_projection_repair_cannot_rewrite_apex_logic_claims() -> None:
    before = planes()
    after = CapabilityPlanes(
        apex_logic_claims=frozenset({"core"}),
        implemented_claims=frozenset({"core"}),
        verified_claims=frozenset({"core"}),
        projected_claims=frozenset({"core"}),
        target_claims=before.target_claims,
    )
    with pytest.raises(ValueError, match="non-source repair changed apex_logic claims"):
        assert_projection_non_interference(
            before,
            after,
            repair_class=RepairClass.PROJECTION_DEFECT,
        )


def test_proof_repair_cannot_delete_experimental_implementation() -> None:
    before = planes()
    after = CapabilityPlanes(
        apex_logic_claims=before.apex_logic_claims,
        implemented_claims=frozenset({"core"}),
        verified_claims=frozenset({"core"}),
        projected_claims=frozenset({"core"}),
        target_claims=before.target_claims,
    )
    with pytest.raises(ValueError, match="non-source repair changed implemented claims"):
        assert_projection_non_interference(
            before,
            after,
            repair_class=RepairClass.PROOF_DEFECT,
        )


def test_projection_repair_cannot_delete_target_architecture() -> None:
    before = planes()
    after = CapabilityPlanes(
        apex_logic_claims=before.apex_logic_claims,
        implemented_claims=before.implemented_claims,
        verified_claims=before.verified_claims,
        projected_claims=before.projected_claims,
        target_claims=frozenset(),
    )
    with pytest.raises(ValueError, match="repair changed protected target claims"):
        assert_projection_non_interference(
            before,
            after,
            repair_class=RepairClass.AUTHORITY_DEFECT,
        )


def test_every_repair_class_has_explicit_source_mutation_policy() -> None:
    for repair_class in RepairClass:
        directive = classify_repair(repair_class)
        assert directive.repair_class is repair_class
        assert directive.mutate_apex_logic_source is (
            repair_class is RepairClass.SOURCE_DEFECT
        )
