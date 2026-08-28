from __future__ import annotations

from operational_cognition.engine import (
    TOP_TIER_QUALITY_CRITERIA,
    AdvanceReceipt,
    ProgressDelta,
    QualityCriterionAssessment,
    QualityDisposition,
    QualityLevel,
)

INTENT_HASH = "a" * 64
VALIDATION_RECEIPT = "github:actions:run:987"
AUTHORITATIVE_REFS = frozenset(
    {
        VALIDATION_RECEIPT,
        "github:commit:abc123",
        f"intent:{INTENT_HASH}",
    }
)


def _criteria() -> dict[str, QualityCriterionAssessment]:
    return {
        criterion: QualityCriterionAssessment(
            disposition=QualityDisposition.PASS,
            evidence_refs=(VALIDATION_RECEIPT,),
        )
        for criterion in TOP_TIER_QUALITY_CRITERIA
    }


def _receipt(
    *,
    criteria: dict[str, QualityCriterionAssessment],
) -> AdvanceReceipt:
    return AdvanceReceipt(
        revision=1,
        intent_hash=INTENT_HASH,
        progress_delta=(
            ProgressDelta(
                dimension="capability",
                description="material forward capability delta",
                before_state_ref="git:before",
                after_state_ref="git:after",
                provider_receipt=VALIDATION_RECEIPT,
            ),
        ),
        quality_level=QualityLevel.TOP_TIER,
        criteria=criteria,
        validation_receipt=VALIDATION_RECEIPT,
        evidence_refs=(VALIDATION_RECEIPT,),
    )


def _blockers(receipt: AdvanceReceipt) -> tuple[str, ...]:
    return receipt.blockers(
        expected_intent_hash=INTENT_HASH,
        expected_validation_receipt=VALIDATION_RECEIPT,
        authoritative_refs=AUTHORITATIVE_REFS,
    )


def test_not_applicable_quality_dimension_requires_explicit_scope_reason() -> None:
    criteria = _criteria()
    criteria["documentation"] = QualityCriterionAssessment(
        disposition=QualityDisposition.NOT_APPLICABLE,
        evidence_refs=(f"intent:{INTENT_HASH}",),
    )

    receipt = _receipt(criteria=criteria)

    assert "not_applicable_reason_missing:documentation" in _blockers(receipt)


def test_not_applicable_quality_dimension_accepts_specific_recorded_reason() -> None:
    criteria = _criteria()
    criteria["documentation"] = QualityCriterionAssessment(
        disposition=QualityDisposition.NOT_APPLICABLE,
        evidence_refs=(f"intent:{INTENT_HASH}",),
        rationale="No contract interface or operation changed.",
    )

    receipt = _receipt(criteria=criteria)

    assert "not_applicable_reason_missing:documentation" not in _blockers(receipt)
    assert receipt.is_top_tier(
        expected_intent_hash=INTENT_HASH,
        expected_validation_receipt=VALIDATION_RECEIPT,
        authoritative_refs=AUTHORITATIVE_REFS,
    )


def test_reason_for_one_dimension_does_not_authorize_another_exclusion() -> None:
    criteria = _criteria()
    criteria["documentation"] = QualityCriterionAssessment(
        disposition=QualityDisposition.NOT_APPLICABLE,
        evidence_refs=(f"intent:{INTENT_HASH}",),
        rationale="No contract interface or operation changed.",
    )
    criteria["security"] = QualityCriterionAssessment(
        disposition=QualityDisposition.NOT_APPLICABLE,
        evidence_refs=(f"intent:{INTENT_HASH}",),
    )

    receipt = _receipt(criteria=criteria)
    blockers = _blockers(receipt)

    assert "not_applicable_reason_missing:documentation" not in blockers
    assert "not_applicable_reason_missing:security" in blockers


def test_passed_quality_dimension_requires_authoritative_evidence() -> None:
    criteria = _criteria()
    criteria["architecture"] = QualityCriterionAssessment(
        disposition=QualityDisposition.PASS,
        evidence_refs=("fabricated:review",),
    )

    receipt = _receipt(criteria=criteria)

    assert "quality_evidence_not_authoritative:architecture" in _blockers(receipt)
