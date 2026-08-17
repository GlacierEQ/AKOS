from __future__ import annotations

import unittest

from operational_cognition.engine import (
    AdvanceReceipt,
    ArtifactReceipt,
    ArtifactStage,
    Capability,
    CognitionRecord,
    DecisionState,
    EvidenceClass,
    OperationClass,
    OperationalCognitionEngine,
    OperatorIntentBinding,
    PhaseReceipt,
    PipelinePhase,
    ProgressDelta,
    QualityCriterionAssessment,
    QualityDisposition,
    QualityLevel,
    SourceKind,
    TOP_TIER_QUALITY_CRITERIA,
    WorkItem,
    completion_summary,
    route_source,
)

EXECUTION_RECEIPT = "github:commit:abc123"
VALIDATION_RECEIPT = "github:actions:run:987"


def capability(**overrides):
    base = dict(
        name="GitHub",
        systems=frozenset({"github"}),
        operations=frozenset(OperationClass),
        source_kinds=frozenset(SourceKind),
        authoritative_for=frozenset({"github"}),
    )
    base.update(overrides)
    return Capability(**base)


def intent_binding(
    *,
    goal: str = "Advance the repository under operator intent",
    expected_outcome: str = "a stronger operational cognition module",
) -> OperatorIntentBinding:
    return OperatorIntentBinding.bind(
        intent_id="intent-001",
        source_ref="conversation:operator-request-001",
        goal=goal,
        expected_outcome=expected_outcome,
    )


def work(**overrides):
    goal = overrides.pop("goal", "Advance the repository under operator intent")
    expected_outcome = overrides.pop(
        "expected_outcome",
        "a stronger operational cognition module",
    )
    binding = overrides.pop(
        "intent_binding",
        intent_binding(goal=goal, expected_outcome=expected_outcome),
    )
    base = dict(
        work_id="AKOS-WORK-001",
        goal=goal,
        target_system="github",
        operation=OperationClass.MUTATE_REVERSIBLE,
        source_kind=SourceKind.PRIVATE_CONNECTED,
        expected_outcome=expected_outcome,
        intent_binding=binding,
        operator_authorized=True,
    )
    base.update(overrides)
    return WorkItem(**base)


def passing_criteria(
    evidence_ref: str = VALIDATION_RECEIPT,
) -> dict[str, QualityCriterionAssessment]:
    return {
        criterion: QualityCriterionAssessment(
            disposition=QualityDisposition.PASS,
            evidence_refs=(evidence_ref,),
        )
        for criterion in TOP_TIER_QUALITY_CRITERIA
    }


def top_tier_receipt(work_item: WorkItem, **overrides):
    base = dict(
        revision=1,
        intent_hash=work_item.intent_binding.content_hash,
        progress_delta=(
            ProgressDelta(
                dimension="capability",
                description="runtime capability materially advanced",
                before_state_ref="git:before:111",
                after_state_ref="git:after:222",
                provider_receipt=VALIDATION_RECEIPT,
            ),
        ),
        quality_level=QualityLevel.TOP_TIER,
        criteria=passing_criteria(),
        validation_receipt=VALIDATION_RECEIPT,
        evidence_refs=(VALIDATION_RECEIPT,),
        prior_gains_preserved=True,
        quality_ceiling_assessed=True,
        known_stronger_path_ignored=False,
        known_blockers=(),
    )
    base.update(overrides)
    return AdvanceReceipt(**base)


def record_verified_execution(record: CognitionRecord) -> None:
    record.record_phase(
        PhaseReceipt(
            phase=PipelinePhase.EXECUTE,
            actor="AKOS",
            target="github",
            result="commit created",
            provider_receipt=EXECUTION_RECEIPT,
        )
    )
    record.record_phase(
        PhaseReceipt(
            phase=PipelinePhase.VALIDATE,
            actor="AKOS",
            target="github",
            result="commit fetched and proof passed",
            provider_receipt=VALIDATION_RECEIPT,
            verified=True,
        )
    )


def record_persistence(record: CognitionRecord) -> None:
    record.record_phase(
        PhaseReceipt(
            phase=PipelinePhase.LEDGER,
            actor="AKOS",
            target="github",
            result="receipt committed",
            artifact="ledger/receipt.md",
            persisted=True,
        )
    )
    record.record_phase(
        PhaseReceipt(
            phase=PipelinePhase.HANDOFF,
            actor="AKOS",
            target="operator",
            result="artifact returned",
            persisted=True,
        )
    )


class OperationalCognitionTests(unittest.TestCase):
    def setUp(self):
        self.engine = OperationalCognitionEngine()

    def test_authoritative_verified_capability_wins(self):
        weak = capability(
            name="Memory",
            systems=frozenset({"*"}),
            authoritative_for=frozenset(),
            verification_supported=False,
            persistence_supported=False,
        )
        strong = capability(name="GitHub")
        selected = self.engine.select_capability(work(), [weak, strong])
        self.assertEqual(selected.name, "GitHub")

    def test_missing_capability_returns_exact_blocker(self):
        record = CognitionRecord(work())
        decision = self.engine.decide(record, [])
        self.assertEqual(decision.state, DecisionState.BLOCKED)
        self.assertIn("mutate_reversible on github", decision.exact_blocker)

    def test_write_requires_operator_authorization(self):
        record = CognitionRecord(work(operator_authorized=False))
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.reason, "write_not_authorized")

    def test_work_goal_cannot_drift_from_immutable_operator_intent(self):
        binding = intent_binding()
        record = CognitionRecord(
            work(
                goal="System substituted objective",
                intent_binding=binding,
            )
        )
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.BLOCKED)
        self.assertEqual(decision.reason, "operator_authority_violation")
        self.assertIn("goal differs", decision.exact_blocker)

    def test_forged_intent_hash_is_rejected(self):
        valid = intent_binding()
        forged = OperatorIntentBinding(
            intent_id=valid.intent_id,
            source_ref=valid.source_ref,
            goal=valid.goal,
            expected_outcome=valid.expected_outcome,
            content_hash="0" * 64,
        )
        record = CognitionRecord(work(intent_binding=forged))
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.reason, "operator_authority_violation")
        self.assertIn("content hash", decision.exact_blocker)

    def test_explicit_system_objective_change_is_rejected(self):
        record = CognitionRecord(work(objective_changed_by_system=True))
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.reason, "operator_authority_violation")

    def test_irreversible_action_requires_explicit_approval(self):
        record = CognitionRecord(
            work(operation=OperationClass.MUTATE_IRREVERSIBLE)
        )
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.reason, "explicit_approval_required")

    def test_plan_does_not_substitute_for_execution(self):
        record = CognitionRecord(work())
        record.record_phase(
            PhaseReceipt(
                phase=PipelinePhase.INTAKE,
                actor="AKOS",
                target="github",
                result="plan written",
            )
        )
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.EXECUTE)
        self.assertEqual(decision.reason, "target_action_not_yet_executed")
        self.assertIn("strongest coherent", decision.next_action)
        self.assertNotIn("smallest", decision.next_action)

    def test_write_claim_without_provider_receipt_is_blocked(self):
        record = CognitionRecord(work())
        record.record_phase(
            PhaseReceipt(
                phase=PipelinePhase.EXECUTE,
                actor="AKOS",
                target="github",
                result="claimed commit",
            )
        )
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.reason, "provider_receipt_missing")

    def test_mutation_cannot_disable_verification(self):
        record = CognitionRecord(work(requires_verification=False))
        record.record_phase(
            PhaseReceipt(
                phase=PipelinePhase.EXECUTE,
                actor="AKOS",
                target="github",
                result="commit created",
                provider_receipt=EXECUTION_RECEIPT,
            )
        )
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.EXECUTE)
        self.assertEqual(decision.reason, "verification_required")

    def test_verified_mutation_without_progress_and_excellence_cannot_complete(self):
        record = CognitionRecord(work())
        record_verified_execution(record)
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.EXECUTE)
        self.assertEqual(decision.reason, "progress_and_excellence_proof_required")
        self.assertIn("TOP_TIER", decision.next_action)

    def test_plain_progress_assertion_is_not_sufficient(self):
        work_item = work()
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        receipt = top_tier_receipt(
            work_item,
            progress_delta=(
                ProgressDelta(
                    dimension="capability",
                    description="changed",
                    before_state_ref="git:same",
                    after_state_ref="git:same",
                    provider_receipt=VALIDATION_RECEIPT,
                ),
            ),
        )
        record.record_advance(receipt)
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.EXECUTE)
        self.assertIn("progress_delta_before_after_identical", decision.next_action)

    def test_progress_delta_requires_authoritative_provider_receipt(self):
        work_item = work()
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        receipt = top_tier_receipt(
            work_item,
            progress_delta=(
                ProgressDelta(
                    dimension="capability",
                    description="materially advanced",
                    before_state_ref="git:before",
                    after_state_ref="git:after",
                    provider_receipt="fabricated:receipt",
                ),
            ),
        )
        record.record_advance(receipt)
        decision = self.engine.decide(record, [capability()])
        self.assertIn(
            "progress_delta_provider_receipt_not_authoritative",
            decision.next_action,
        )

    def test_baseline_quality_is_not_excellence(self):
        work_item = work()
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        record.record_advance(
            top_tier_receipt(work_item, quality_level=QualityLevel.BASELINE)
        )
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.reason, "progress_or_excellence_below_top_tier")
        self.assertIn("quality_level_below_top_tier", decision.next_action)

    def test_quality_evidence_must_bind_to_authoritative_receipt(self):
        work_item = work()
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        criteria = passing_criteria(evidence_ref="fabricated:ci")
        record.record_advance(top_tier_receipt(work_item, criteria=criteria))
        decision = self.engine.decide(record, [capability()])
        self.assertIn("quality_evidence_not_authoritative", decision.next_action)

    def test_global_evidence_must_include_validation_receipt(self):
        work_item = work()
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        record.record_advance(
            top_tier_receipt(work_item, evidence_refs=(EXECUTION_RECEIPT,))
        )
        decision = self.engine.decide(record, [capability()])
        self.assertIn("authoritative_validation_evidence_missing", decision.next_action)

    def test_advance_receipt_must_bind_to_operator_intent(self):
        work_item = work()
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        record.record_advance(top_tier_receipt(work_item, intent_hash="f" * 64))
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.BLOCKED)
        self.assertEqual(decision.reason, "operator_authority_violation")

    def test_known_stronger_feasible_path_cannot_be_ignored(self):
        work_item = work()
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        record.record_advance(
            top_tier_receipt(work_item, known_stronger_path_ignored=True)
        )
        decision = self.engine.decide(record, [capability()])
        self.assertIn("known_stronger_feasible_path_ignored", decision.next_action)

    def test_failed_quality_dimension_cannot_be_called_top_tier(self):
        work_item = work()
        criteria = passing_criteria()
        criteria["failure_handling"] = QualityCriterionAssessment(
            disposition=QualityDisposition.FAIL,
            evidence_refs=(VALIDATION_RECEIPT,),
        )
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        record.record_advance(top_tier_receipt(work_item, criteria=criteria))
        decision = self.engine.decide(record, [capability()])
        self.assertIn("quality_criterion_failed:failure_handling", decision.next_action)

    def test_repaired_advance_receipt_supersedes_without_losing_history(self):
        work_item = work()
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        record.record_advance(
            top_tier_receipt(
                work_item,
                revision=1,
                quality_level=QualityLevel.BASELINE,
            )
        )
        first_decision = self.engine.decide(record, [capability()])
        self.assertEqual(first_decision.state, DecisionState.EXECUTE)

        record.record_advance(top_tier_receipt(work_item, revision=2))
        record_persistence(record)
        final_decision = self.engine.decide(record, [capability()])
        self.assertEqual(final_decision.state, DecisionState.COMPLETE)
        self.assertEqual(len(record.advance_receipts), 2)
        self.assertEqual(record.advance_receipt.revision, 2)

    def test_advance_revision_cannot_skip_audit_history(self):
        work_item = work()
        record = CognitionRecord(work_item)
        with self.assertRaises(ValueError):
            record.record_advance(top_tier_receipt(work_item, revision=2))

    def test_verified_but_unpersisted_work_is_not_complete(self):
        work_item = work()
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        record.record_advance(top_tier_receipt(work_item))
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.reason, "persistence_required")

    def test_complete_requires_progress_top_tier_quality_proof_and_persistence(self):
        work_item = work()
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        record.record_advance(top_tier_receipt(work_item))
        record_persistence(record)
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.COMPLETE)
        self.assertEqual(
            decision.reason,
            "progress_top_tier_excellence_verified_and_persisted",
        )

    def test_completion_reason_does_not_claim_persistence_when_skipped(self):
        work_item = work(requires_persistence=False)
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        record.record_advance(top_tier_receipt(work_item))
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.COMPLETE)
        self.assertEqual(decision.reason, "progress_top_tier_excellence_verified")

    def test_completion_summary_preserves_quality_and_blocker_record(self):
        work_item = work(requires_persistence=False)
        record = CognitionRecord(work_item)
        record_verified_execution(record)
        record.record_advance(top_tier_receipt(work_item))
        decision = self.engine.decide(record, [capability()])
        summary = completion_summary(record, decision)
        advance = summary["advance"]
        self.assertIn("criteria", advance)
        self.assertIn("known_blockers", advance)
        self.assertIn("progress_delta", advance)
        self.assertTrue(summary["operator_intent"]["preserved"])
        self.assertEqual(len(summary["advance_history"]), 1)

    def test_read_only_analysis_does_not_require_mutation_advance_receipt(self):
        analysis_work = work(
            operation=OperationClass.ANALYZE,
            requires_persistence=False,
        )
        record = CognitionRecord(analysis_work)
        record.record_phase(
            PhaseReceipt(
                phase=PipelinePhase.EXECUTE,
                actor="AKOS",
                target="github",
                result="analysis executed",
                provider_receipt="analysis:abc123",
            )
        )
        record.record_phase(
            PhaseReceipt(
                phase=PipelinePhase.VALIDATE,
                actor="AKOS",
                target="github",
                result="analysis verified",
                provider_receipt="analysis:abc123",
                verified=True,
            )
        )
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.COMPLETE)

    def test_architect_assertion_is_active_but_not_auto_verified(self):
        record = CognitionRecord(work())
        claim = record.register_claim(
            "The actor continued after notice.",
            EvidenceClass.ARCHITECT_ASSERTION,
            actor="CSEA",
        )
        self.assertTrue(claim.is_active_allegation)
        self.assertFalse(claim.is_verified)

    def test_pipeline_and_artifact_regression_are_rejected(self):
        record = CognitionRecord(work())
        record.record_phase(
            PhaseReceipt(
                phase=PipelinePhase.VALIDATE,
                actor="AKOS",
                target="github",
                result="validated",
            )
        )
        with self.assertRaises(ValueError):
            record.record_phase(
                PhaseReceipt(
                    phase=PipelinePhase.EXECUTE,
                    actor="AKOS",
                    target="github",
                    result="late execution",
                )
            )

        record.record_artifact(
            ArtifactReceipt(
                stage=ArtifactStage.VERIFIED,
                artifact_id="artifact-1",
                result="verified",
            )
        )
        with self.assertRaises(ValueError):
            record.record_artifact(
                ArtifactReceipt(
                    stage=ArtifactStage.PARSED,
                    artifact_id="artifact-1",
                    result="late parse",
                )
            )

    def test_source_routing_is_explicit(self):
        self.assertEqual(
            route_source(SourceKind.PRIVATE_CONNECTED),
            "connected_private_source",
        )
        self.assertEqual(
            route_source(SourceKind.PUBLIC_FRESH),
            "current_public_web_or_primary_api",
        )


if __name__ == "__main__":
    unittest.main()
