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
        canonical_claims=frozenset({"core", "experimental", "integration-design"}),
        implemented_claims=frozenset({"core", "experimental"}),
        verified_claims=frozenset({"core"}),
        projected_claims=frozenset({"core"}),
        target_claims=frozenset({"integration-design", "hardware-path"}),
    )


def test_machine_contract_preserves_source_and_target_state() -> None:
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    invariants = set(contract["required_invariants"])
    assert "sanitized_or_public_output_never_overwrites_the_source_it_sanitized" in invariants
    assert "verification_failure_changes_evidence_or_projection_state_not_canonical_identity" in invariants
    assert "unproven_target_architecture_remains_preserved_as_target_architecture" in invariants
    assert contract["projection_rule"]["projection_may_overwrite_canonical"] is False
    assert contract["projection_rule"]["projection_may_delete_canonical"] is False


def test_projection_can_narrow_without_narrowing_capability() -> None:
    before = planes()
    after = before.with_projection(frozenset())
    assert_projection_non_interference(
        before,
        after,
        repair_class=RepairClass.PROJECTION_DEFECT,
    )
    assert after.canonical_claims == before.canonical_claims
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


def test_projection_repair_cannot_rewrite_canonical_claims() -> None:
    before = planes()
    after = CapabilityPlanes(
        canonical_claims=frozenset({"core"}),
        implemented_claims=frozenset({"core"}),
        verified_claims=frozenset({"core"}),
        projected_claims=frozenset({"core"}),
        target_claims=before.target_claims,
    )
    with pytest.raises(ValueError, match="non-source repair changed canonical claims"):
        assert_projection_non_interference(
            before,
            after,
            repair_class=RepairClass.PROJECTION_DEFECT,
        )


def test_proof_repair_cannot_delete_experimental_implementation() -> None:
    before = planes()
    after = CapabilityPlanes(
        canonical_claims=before.canonical_claims,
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
        canonical_claims=before.canonical_claims,
        implemented_claims=before.implemented_claims,
        verified_claims=before.verified_claims,
        projected_claims=before.projected_claims,
        target_claims=frozenset(),
    )
    with pytest.raises(ValueError, match="non-source repair changed target claims"):
        assert_projection_non_interference(
            before,
            after,
            repair_class=RepairClass.AUTHORITY_DEFECT,
        )


def test_only_source_defect_authorizes_canonical_source_mutation() -> None:
    for repair_class in RepairClass:
        directive = classify_repair(repair_class)
        assert directive.mutate_canonical_source is (
            repair_class is RepairClass.SOURCE_DEFECT
        )
