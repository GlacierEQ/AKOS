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
    PhaseReceipt,
    PipelinePhase,
    QualityDisposition,
    QualityLevel,
    SourceKind,
    TOP_TIER_QUALITY_CRITERIA,
    WorkItem,
    route_source,
)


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


def work(**overrides):
    base = dict(
        work_id="AKOS-WORK-001",
        goal="Advance the repository under operator intent",
        target_system="github",
        operation=OperationClass.MUTATE_REVERSIBLE,
        source_kind=SourceKind.PRIVATE_CONNECTED,
        expected_outcome="a stronger operational cognition module",
        operator_authorized=True,
    )
    base.update(overrides)
    return WorkItem(**base)


def top_tier_receipt(**overrides):
    base = dict(
        progress_delta=("runtime capability materially advanced",),
        quality_level=QualityLevel.TOP_TIER,
        criteria={
            criterion: QualityDisposition.PASS
            for criterion in TOP_TIER_QUALITY_CRITERIA
        },
        evidence_refs=("github:commit:abc123", "ci:run:987"),
        operator_intent_preserved=True,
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
            provider_receipt="commit:abc123",
        )
    )
    record.record_phase(
        PhaseReceipt(
            phase=PipelinePhase.VALIDATE,
            actor="AKOS",
            target="github",
            result="commit fetched and tests passed",
            provider_receipt="commit:abc123",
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

    def test_operator_intent_cannot_be_overridden_by_system(self):
        record = CognitionRecord(work(objective_changed_by_system=True))
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.BLOCKED)
        self.assertEqual(decision.reason, "operator_authority_violation")
        self.assertIn("may not silently revise", decision.exact_blocker)

    def test_operator_intent_must_remain_preserved(self):
        record = CognitionRecord(work(operator_intent_preserved=False))
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.BLOCKED)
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

    def test_verified_mutation_without_progress_and_excellence_cannot_complete(self):
        record = CognitionRecord(work())
        record_verified_execution(record)
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.EXECUTE)
        self.assertEqual(decision.reason, "progress_and_excellence_proof_required")
        self.assertIn("TOP_TIER", decision.next_action)

    def test_baseline_quality_is_not_excellence(self):
        record = CognitionRecord(work())
        record_verified_execution(record)
        record.record_advance(
            top_tier_receipt(quality_level=QualityLevel.BASELINE)
        )
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.EXECUTE)
        self.assertEqual(decision.reason, "progress_or_excellence_below_top_tier")
        self.assertIn("quality_level_below_top_tier", decision.next_action)

    def test_missing_progress_delta_forces_more_engineering(self):
        record = CognitionRecord(work())
        record_verified_execution(record)
        record.record_advance(top_tier_receipt(progress_delta=()))
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.EXECUTE)
        self.assertIn("positive_forward_progress_delta_missing", decision.next_action)

    def test_known_stronger_feasible_path_cannot_be_ignored(self):
        record = CognitionRecord(work())
        record_verified_execution(record)
        record.record_advance(
            top_tier_receipt(known_stronger_path_ignored=True)
        )
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.EXECUTE)
        self.assertIn("known_stronger_feasible_path_ignored", decision.next_action)

    def test_failed_quality_dimension_cannot_be_called_top_tier(self):
        criteria = {
            criterion: QualityDisposition.PASS
            for criterion in TOP_TIER_QUALITY_CRITERIA
        }
        criteria["failure_handling"] = QualityDisposition.FAIL
        record = CognitionRecord(work())
        record_verified_execution(record)
        record.record_advance(top_tier_receipt(criteria=criteria))
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.EXECUTE)
        self.assertIn("quality_criterion_failed:failure_handling", decision.next_action)

    def test_advance_receipt_operator_displacement_is_hard_failure(self):
        record = CognitionRecord(work())
        record_verified_execution(record)
        record.record_advance(
            top_tier_receipt(operator_intent_preserved=False)
        )
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.BLOCKED)
        self.assertEqual(decision.reason, "operator_authority_violation")

    def test_verified_but_unpersisted_work_is_not_complete(self):
        record = CognitionRecord(work())
        record_verified_execution(record)
        record.record_advance(top_tier_receipt())
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.reason, "persistence_required")

    def test_complete_requires_progress_top_tier_quality_proof_and_persistence(self):
        record = CognitionRecord(work())
        record_verified_execution(record)
        record.record_advance(top_tier_receipt())
        record_persistence(record)
        decision = self.engine.decide(record, [capability()])
        self.assertEqual(decision.state, DecisionState.COMPLETE)
        self.assertEqual(
            decision.reason,
            "progress_top_tier_excellence_verified_and_persisted",
        )

    def test_read_only_analysis_does_not_require_mutation_advance_receipt(self):
        record = CognitionRecord(
            work(
                operation=OperationClass.ANALYZE,
                requires_persistence=False,
            )
        )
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
