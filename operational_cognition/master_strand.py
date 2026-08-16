from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class BranchDisposition(str, Enum):
    """APEX branch dispositions.

    Dispositions describe how useful capability should continue to evolve. None
    of them grants provider-ref deletion authority. Physical deletion is a
    separate operator-controlled act because a branch is both executable state
    and provenance.
    """

    ACTIVE = "active"
    COEXIST = "coexist"
    COMPOSE = "compose"
    TRANSPLANT = "transplant"
    QUARANTINE = "quarantine"
    SUPERSEDED = "superseded"
    BLOCKED = "blocked"


@dataclass(frozen=True)
class BranchAssessment:
    repository: str
    branch: str
    primary_branch: str
    head_sha: str
    ahead_by: int
    behind_by: int
    changed_files: tuple[str, ...] = ()
    associated_pr: int | None = None
    merge_conflict: bool = False
    verified: bool = False
    security_or_secret_risk: bool = False
    duplicate_or_superseded: bool = False
    belongs_here: bool = True
    destination_repository: str | None = None
    destination_branch: str = "main"
    unique_capabilities: tuple[str, ...] = ()
    functional_equivalence_verified: bool = False
    lineage_preserved: bool = False
    operator_retire_authorized: bool = False
    notes: str | None = None

    def validate(self) -> None:
        for name, value in {
            "repository": self.repository,
            "branch": self.branch,
            "primary_branch": self.primary_branch,
            "head_sha": self.head_sha,
        }.items():
            if not value.strip():
                raise ValueError(f"{name} is required")
        if self.ahead_by < 0 or self.behind_by < 0:
            raise ValueError("ahead_by and behind_by cannot be negative")
        if self.destination_repository == self.repository and not self.belongs_here:
            raise ValueError(
                "a branch marked as belonging elsewhere cannot target the same repository"
            )
        if self.functional_equivalence_verified and not self.duplicate_or_superseded:
            raise ValueError(
                "functional equivalence is meaningful only for a duplicate/superseded candidate"
            )
        if self.operator_retire_authorized and not self.lineage_preserved:
            raise ValueError("retirement authorization requires preserved lineage")


@dataclass(frozen=True)
class StrandDecision:
    disposition: BranchDisposition
    reason: str
    source_repository: str
    source_branch: str
    source_sha: str
    destination_repository: str | None = None
    destination_branch: str | None = None
    required_actions: tuple[str, ...] = ()
    retirement_eligible: bool = False
    exact_blocker: str | None = None


@dataclass(frozen=True)
class RetirementReceipt:
    """Evidence for lifecycle retirement, never implicit provider deletion."""

    repository: str
    branch: str
    source_sha: str
    disposition: BranchDisposition
    lineage_preserved: bool
    unique_value_preserved: bool
    functional_equivalence_verified: bool
    operator_retire_authorized: bool
    replacement_repository: str | None = None
    replacement_sha: str | None = None
    verification_receipt: str | None = None
    lineage_receipt: str | None = None
    pr_closed: bool = False
    provider_deleted: bool = False


@dataclass(frozen=True)
class RetirementGateResult:
    safe_to_retire: bool
    provider_deletion_allowed: bool
    exact_blocker: str | None
    missing_requirements: tuple[str, ...]


class MasterStrandEngine:
    """Preserve branch capability while selecting its strongest APEX evolution path.

    The engine may recommend composition, coexistence, transplantation,
    quarantine, or evidence-backed supersession. It never makes convergence to
    one branch the goal and never converts branch comparison into deletion
    authority.
    """

    def decide(self, assessment: BranchAssessment) -> StrandDecision:
        try:
            assessment.validate()
        except ValueError as exc:
            return StrandDecision(
                disposition=BranchDisposition.BLOCKED,
                reason="invalid_branch_assessment",
                source_repository=assessment.repository,
                source_branch=assessment.branch,
                source_sha=assessment.head_sha,
                exact_blocker=str(exc),
            )

        if assessment.branch == assessment.primary_branch:
            return StrandDecision(
                disposition=BranchDisposition.ACTIVE,
                reason="primary_working_face",
                source_repository=assessment.repository,
                source_branch=assessment.branch,
                source_sha=assessment.head_sha,
                destination_repository=assessment.repository,
                destination_branch=assessment.primary_branch,
            )

        if assessment.security_or_secret_risk:
            return StrandDecision(
                disposition=BranchDisposition.QUARANTINE,
                reason="unsafe_content_requires_preserved_isolated_lineage",
                source_repository=assessment.repository,
                source_branch=assessment.branch,
                source_sha=assessment.head_sha,
                required_actions=(
                    "preserve exact source SHA and risk classification",
                    "isolate the risky ref from active execution surfaces",
                    "extract reviewed safe capability without rewriting source history",
                    "rotate or remove exposed credentials where separately authorized",
                    "verify any clean derivative implementation",
                ),
                retirement_eligible=False,
            )

        if not assessment.belongs_here:
            if not assessment.destination_repository:
                return StrandDecision(
                    disposition=BranchDisposition.BLOCKED,
                    reason="destination_repository_unresolved",
                    source_repository=assessment.repository,
                    source_branch=assessment.branch,
                    source_sha=assessment.head_sha,
                    exact_blocker=(
                        "valuable capability belongs elsewhere but no destination repository "
                        "has been identified"
                    ),
                    required_actions=(
                        "classify capability by architecture lane and data ownership",
                        "select the best-fit destination without modifying the source ref",
                    ),
                )
            return StrandDecision(
                disposition=BranchDisposition.TRANSPLANT,
                reason="valuable_capability_belongs_to_another_architecture_lane",
                source_repository=assessment.repository,
                source_branch=assessment.branch,
                source_sha=assessment.head_sha,
                destination_repository=assessment.destination_repository,
                destination_branch=assessment.destination_branch,
                required_actions=(
                    "inventory unique capability and tests on the source ref",
                    "transplant or adapt the capability into the destination lane",
                    "verify destination behavior and interfaces",
                    "record source-to-destination lineage",
                    "preserve the source ref as provenance until operator-authorized retirement",
                ),
                retirement_eligible=False,
                exact_blocker="destination proof required before lifecycle supersession",
            )

        # A zero diff against the primary branch proves only that there is no
        # current textual delta. It does not prove that provenance, historical
        # experiments, release identity, or external references have no value.
        if assessment.ahead_by == 0 and not assessment.changed_files:
            eligible = (
                assessment.duplicate_or_superseded
                and assessment.functional_equivalence_verified
                and assessment.lineage_preserved
                and assessment.operator_retire_authorized
            )
            return StrandDecision(
                disposition=(
                    BranchDisposition.SUPERSEDED if eligible else BranchDisposition.COEXIST
                ),
                reason=(
                    "equivalent_lineage_operator_authorized_for_retirement"
                    if eligible
                    else "no_current_delta_is_not_proof_of_no_unique_value"
                ),
                source_repository=assessment.repository,
                source_branch=assessment.branch,
                source_sha=assessment.head_sha,
                destination_repository=assessment.repository,
                destination_branch=assessment.primary_branch,
                required_actions=(
                    "preserve source identity and lineage",
                    "check unique capability, historical purpose, and external references",
                    "retire lifecycle status only after explicit equivalence proof and operator authority",
                ),
                retirement_eligible=eligible,
            )

        if assessment.duplicate_or_superseded:
            eligible = (
                assessment.functional_equivalence_verified
                and assessment.lineage_preserved
                and assessment.operator_retire_authorized
                and not assessment.unique_capabilities
            )
            return StrandDecision(
                disposition=(
                    BranchDisposition.SUPERSEDED if eligible else BranchDisposition.COEXIST
                ),
                reason=(
                    "verified_equivalent_supersession_with_preserved_lineage"
                    if eligible
                    else "duplicate_signal_requires_unique_value_and_equivalence_proof"
                ),
                source_repository=assessment.repository,
                source_branch=assessment.branch,
                source_sha=assessment.head_sha,
                destination_repository=assessment.repository,
                destination_branch=assessment.primary_branch,
                required_actions=(
                    "compare behavior, interfaces, tests, history, and unique capabilities",
                    "prove replacement equivalence for every valuable prior gain",
                    "preserve lineage independently of lifecycle state",
                    "retain coexistence when either implementation remains non-dominated",
                ),
                retirement_eligible=eligible,
                exact_blocker=(
                    None
                    if eligible
                    else "retirement requires zero unpreserved unique value, equivalence proof, lineage preservation, and operator authority"
                ),
            )

        if assessment.merge_conflict:
            return StrandDecision(
                disposition=BranchDisposition.COMPOSE,
                reason="valuable_divergence_requires_reconstruction_without_source_erasure",
                source_repository=assessment.repository,
                source_branch=assessment.branch,
                source_sha=assessment.head_sha,
                destination_repository=assessment.repository,
                destination_branch=assessment.primary_branch,
                required_actions=(
                    "inventory exact unique files, behavior, tests, interfaces, and intent",
                    "reconstruct the strongest compatible composition on a fresh branch",
                    "verify against the strongest properties of both implementations",
                    "preserve the source ref and lineage regardless of composition outcome",
                ),
                retirement_eligible=False,
            )

        # Divergent valuable work is not presumed to belong on one mainline.
        # Verified branches can remain specialized peers; unverified branches
        # become composition candidates until evidence establishes the better
        # architecture.
        disposition = (
            BranchDisposition.COEXIST if assessment.verified else BranchDisposition.COMPOSE
        )
        return StrandDecision(
            disposition=disposition,
            reason=(
                "verified_specialist_remains_independently_valuable"
                if assessment.verified
                else "divergent_capability_requires_comparison_and_composition_proof"
            ),
            source_repository=assessment.repository,
            source_branch=assessment.branch,
            source_sha=assessment.head_sha,
            destination_repository=assessment.repository,
            destination_branch=assessment.primary_branch,
            required_actions=(
                "inventory unique capability and intended specialization",
                "compare the branch against the primary and other credible implementations",
                "compose only where the combined system creates verified net gain",
                "preserve non-dominated specialist behavior and lineage",
                "define the next APEX experiment or integration cursor",
            ),
            retirement_eligible=False,
        )


class BranchRetirementGate:
    """Allow lifecycle retirement only after value and authority are explicit.

    This gate deliberately never grants physical provider deletion. Provider ref
    deletion is outside this engine because preserved provenance is a capability,
    not clutter.
    """

    def evaluate(self, receipt: RetirementReceipt) -> RetirementGateResult:
        missing: list[str] = []

        if receipt.disposition == BranchDisposition.ACTIVE:
            missing.append("active working face cannot be retired")
        if receipt.disposition not in {BranchDisposition.SUPERSEDED}:
            missing.append("branch must be evidence-backed superseded before retirement")
        if not receipt.lineage_preserved:
            missing.append("lineage preserved")
        if not receipt.lineage_receipt:
            missing.append("lineage receipt")
        if not receipt.unique_value_preserved:
            missing.append("unique value preserved or proven absent")
        if not receipt.functional_equivalence_verified:
            missing.append("functional equivalence verified")
        if not receipt.verification_receipt:
            missing.append("replacement/equivalence verification receipt")
        if not receipt.operator_retire_authorized:
            missing.append("explicit operator retirement authority")
        if receipt.provider_deleted:
            missing.append("provider ref deletion is not authorized by this gate")

        return RetirementGateResult(
            safe_to_retire=not missing,
            provider_deletion_allowed=False,
            exact_blocker=(
                None
                if not missing
                else "branch retirement blocked: " + ", ".join(missing)
            ),
            missing_requirements=tuple(missing),
        )


# Compatibility aliases preserve callers while removing destructive semantics.
# They now resolve to the retirement model above and can never authorize provider
# deletion. New code should use the retirement names.
ExtinctionReceipt = RetirementReceipt
ExtinctionGateResult = RetirementGateResult
BranchExtinctionGate = BranchRetirementGate


def summarize_decisions(decisions: Iterable[StrandDecision]) -> dict[str, object]:
    items = tuple(decisions)
    counts = {
        disposition.value: sum(
            1 for item in items if item.disposition == disposition
        )
        for disposition in BranchDisposition
    }
    return {
        "total": len(items),
        "counts": counts,
        "retirement_eligible": [
            {
                "repository": item.source_repository,
                "branch": item.source_branch,
                "source_sha": item.source_sha,
            }
            for item in items
            if item.retirement_eligible
        ],
        "blocked": [
            {
                "repository": item.source_repository,
                "branch": item.source_branch,
                "blocker": item.exact_blocker,
            }
            for item in items
            if item.disposition == BranchDisposition.BLOCKED
        ],
    }
