from __future__ import annotations

from operational_cognition.engine import (
    AdvanceReceipt,
    QualityDisposition,
    QualityLevel,
    TOP_TIER_QUALITY_CRITERIA,
)


def _criteria() -> dict[str, QualityDisposition]:
    return {
        criterion: QualityDisposition.PASS
        for criterion in TOP_TIER_QUALITY_CRITERIA
    }


def _receipt(
    *,
    criteria: dict[str, QualityDisposition],
    evidence_refs: tuple[str, ...],
) -> AdvanceReceipt:
    return AdvanceReceipt(
        progress_delta=("material forward capability delta",),
        quality_level=QualityLevel.TOP_TIER,
        criteria=criteria,
        evidence_refs=evidence_refs,
    )


def test_not_applicable_quality_dimension_requires_explicit_scope_reason() -> None:
    criteria = _criteria()
    criteria["documentation"] = QualityDisposition.NOT_APPLICABLE

    receipt = _receipt(
        criteria=criteria,
        evidence_refs=("github:commit:abc123",),
    )

    assert "not_applicable_reason_missing:documentation" in receipt.blockers()
    assert not receipt.is_top_tier()


def test_not_applicable_quality_dimension_accepts_specific_recorded_reason() -> None:
    criteria = _criteria()
    criteria["documentation"] = QualityDisposition.NOT_APPLICABLE

    receipt = _receipt(
        criteria=criteria,
        evidence_refs=(
            "github:commit:abc123",
            "not_applicable:documentation:no contract interface or operation changed",
        ),
    )

    assert "not_applicable_reason_missing:documentation" not in receipt.blockers()
    assert receipt.is_top_tier()


def test_reason_for_one_dimension_does_not_authorize_another_exclusion() -> None:
    criteria = _criteria()
    criteria["documentation"] = QualityDisposition.NOT_APPLICABLE
    criteria["security"] = QualityDisposition.NOT_APPLICABLE

    receipt = _receipt(
        criteria=criteria,
        evidence_refs=(
            "github:commit:abc123",
            "not_applicable:documentation:no contract interface or operation changed",
        ),
    )

    assert "not_applicable_reason_missing:documentation" not in receipt.blockers()
    assert "not_applicable_reason_missing:security" in receipt.blockers()
    assert not receipt.is_top_tier()
