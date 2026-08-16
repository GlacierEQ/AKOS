from __future__ import annotations

import unittest

from operational_cognition.master_strand import (
    BranchAssessment,
    BranchDisposition,
    BranchRetirementGate,
    MasterStrandEngine,
    RetirementReceipt,
)


class MasterStrandTests(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = MasterStrandEngine()
        self.gate = BranchRetirementGate()

    def assessment(self, **overrides) -> BranchAssessment:
        base = dict(
            repository="GlacierEQ/AKOS",
            branch="feature/power",
            primary_branch="main",
            head_sha="a" * 40,
            ahead_by=2,
            behind_by=0,
            changed_files=("runtime.py", "test_runtime.py"),
        )
        base.update(overrides)
        return BranchAssessment(**base)

    def test_primary_working_face_is_active(self) -> None:
        decision = self.engine.decide(
            self.assessment(branch="main", primary_branch="main")
        )
        self.assertEqual(decision.disposition, BranchDisposition.ACTIVE)
        self.assertFalse(decision.retirement_eligible)

    def test_zero_text_delta_does_not_create_deletion_authority(self) -> None:
        decision = self.engine.decide(
            self.assessment(ahead_by=0, changed_files=())
        )
        self.assertEqual(decision.disposition, BranchDisposition.COEXIST)
        self.assertFalse(decision.retirement_eligible)
        self.assertIn("not_proof_of_no_unique_value", decision.reason)

    def test_zero_delta_can_be_lifecycle_superseded_only_with_full_proof_and_authority(self) -> None:
        decision = self.engine.decide(
            self.assessment(
                ahead_by=0,
                changed_files=(),
                duplicate_or_superseded=True,
                functional_equivalence_verified=True,
                lineage_preserved=True,
                operator_retire_authorized=True,
            )
        )
        self.assertEqual(decision.disposition, BranchDisposition.SUPERSEDED)
        self.assertTrue(decision.retirement_eligible)

    def test_duplicate_signal_preserves_coexistence_when_unique_value_exists(self) -> None:
        decision = self.engine.decide(
            self.assessment(
                duplicate_or_superseded=True,
                functional_equivalence_verified=True,
                lineage_preserved=True,
                operator_retire_authorized=True,
                unique_capabilities=("specialist-runtime",),
            )
        )
        self.assertEqual(decision.disposition, BranchDisposition.COEXIST)
        self.assertFalse(decision.retirement_eligible)

    def test_verified_divergent_branch_can_remain_specialist_peer(self) -> None:
        decision = self.engine.decide(self.assessment(verified=True))
        self.assertEqual(decision.disposition, BranchDisposition.COEXIST)
        self.assertIn("specialist", decision.reason)

    def test_unverified_divergence_becomes_composition_candidate_not_forced_absorption(self) -> None:
        decision = self.engine.decide(self.assessment(verified=False))
        self.assertEqual(decision.disposition, BranchDisposition.COMPOSE)
        self.assertFalse(decision.retirement_eligible)

    def test_wrong_repo_capability_is_transplanted_without_source_erasure(self) -> None:
        decision = self.engine.decide(
            self.assessment(
                belongs_here=False,
                destination_repository="GlacierEQ/FILEBOSS",
            )
        )
        self.assertEqual(decision.disposition, BranchDisposition.TRANSPLANT)
        self.assertEqual(decision.destination_repository, "GlacierEQ/FILEBOSS")
        self.assertFalse(decision.retirement_eligible)
        self.assertTrue(
            any("preserve the source ref" in action for action in decision.required_actions)
        )

    def test_unresolved_destination_blocks(self) -> None:
        decision = self.engine.decide(
            self.assessment(belongs_here=False, destination_repository=None)
        )
        self.assertEqual(decision.disposition, BranchDisposition.BLOCKED)
        self.assertIn("no destination repository", decision.exact_blocker)

    def test_conflict_reconstructs_composition_without_source_erasure(self) -> None:
        decision = self.engine.decide(self.assessment(merge_conflict=True))
        self.assertEqual(decision.disposition, BranchDisposition.COMPOSE)
        self.assertFalse(decision.retirement_eligible)
        self.assertTrue(
            any("preserve the source ref" in action for action in decision.required_actions)
        )

    def test_secret_risk_quarantines_and_preserves_lineage(self) -> None:
        decision = self.engine.decide(
            self.assessment(security_or_secret_risk=True)
        )
        self.assertEqual(decision.disposition, BranchDisposition.QUARANTINE)
        self.assertFalse(decision.retirement_eligible)
        self.assertTrue(
            any("preserve exact source SHA" in action for action in decision.required_actions)
        )

    def test_retirement_gate_requires_equivalence_lineage_value_and_operator_authority(self) -> None:
        result = self.gate.evaluate(
            RetirementReceipt(
                repository="GlacierEQ/AKOS",
                branch="feature/power",
                source_sha="a" * 40,
                disposition=BranchDisposition.SUPERSEDED,
                lineage_preserved=False,
                unique_value_preserved=False,
                functional_equivalence_verified=False,
                operator_retire_authorized=False,
            )
        )
        self.assertFalse(result.safe_to_retire)
        self.assertFalse(result.provider_deletion_allowed)
        self.assertIn("lineage preserved", result.missing_requirements)
        self.assertIn("functional equivalence verified", result.missing_requirements)
        self.assertIn("explicit operator retirement authority", result.missing_requirements)

    def test_lifecycle_retirement_can_pass_but_never_authorizes_provider_deletion(self) -> None:
        result = self.gate.evaluate(
            RetirementReceipt(
                repository="GlacierEQ/AKOS",
                branch="feature/power",
                source_sha="a" * 40,
                disposition=BranchDisposition.SUPERSEDED,
                lineage_preserved=True,
                unique_value_preserved=True,
                functional_equivalence_verified=True,
                operator_retire_authorized=True,
                replacement_repository="GlacierEQ/AKOS",
                replacement_sha="b" * 40,
                verification_receipt="runner:job-1",
                lineage_receipt="ledger:branch-1",
                pr_closed=True,
                provider_deleted=False,
            )
        )
        self.assertTrue(result.safe_to_retire)
        self.assertFalse(result.provider_deletion_allowed)
        self.assertIsNone(result.exact_blocker)

    def test_provider_deletion_is_never_approved_by_retirement_gate(self) -> None:
        result = self.gate.evaluate(
            RetirementReceipt(
                repository="GlacierEQ/AKOS",
                branch="feature/power",
                source_sha="a" * 40,
                disposition=BranchDisposition.SUPERSEDED,
                lineage_preserved=True,
                unique_value_preserved=True,
                functional_equivalence_verified=True,
                operator_retire_authorized=True,
                verification_receipt="runner:job-1",
                lineage_receipt="ledger:branch-1",
                provider_deleted=True,
            )
        )
        self.assertFalse(result.safe_to_retire)
        self.assertFalse(result.provider_deletion_allowed)
        self.assertIn(
            "provider ref deletion is not authorized by this gate",
            result.missing_requirements,
        )

    def test_active_branch_cannot_be_retired(self) -> None:
        result = self.gate.evaluate(
            RetirementReceipt(
                repository="GlacierEQ/AKOS",
                branch="main",
                source_sha="a" * 40,
                disposition=BranchDisposition.ACTIVE,
                lineage_preserved=True,
                unique_value_preserved=True,
                functional_equivalence_verified=True,
                operator_retire_authorized=True,
                verification_receipt="runner:job-1",
                lineage_receipt="ledger:main",
            )
        )
        self.assertFalse(result.safe_to_retire)
        self.assertIn("active working face cannot be retired", result.missing_requirements)


if __name__ == "__main__":
    unittest.main()
