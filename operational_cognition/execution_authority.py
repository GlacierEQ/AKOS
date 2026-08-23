from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Iterable


class AuthorityDisposition(str, Enum):
    """The action AKOS takes after evaluating execution stability."""

    EXECUTE = "execute"
    STABILIZE = "stabilize"
    CONFIRM = "confirm"
    BLOCK = "block"


class ConfirmationTrigger(str, Enum):
    """Conditions that genuinely require an explicit Operator decision."""

    DESTRUCTIVE_OR_IRREVERSIBLE = "destructive_or_irreversible"
    MATERIAL_AMBIGUITY = "material_ambiguity"
    SCOPE_EXPANSION = "scope_expansion"
    OBJECTIVE_CHANGE = "objective_change"
    UNCONTROLLED_EXTERNAL_EFFECT = "uncontrolled_external_effect"
    LEGAL_OR_PUBLIC_FILING_NOT_REQUESTED = "legal_or_public_filing_not_requested"
    SECRETS_CREDENTIALS_OR_PRIVILEGE_CHANGE = (
        "secrets_credentials_or_privilege_change"
    )
    NEW_COST = "new_cost"
    SERVICE_INTERRUPTION_RISK = "service_interruption_risk"
    ROLLBACK_UNAVAILABLE_OR_UNVERIFIED = "rollback_unavailable_or_unverified"


@dataclass(frozen=True, slots=True)
class ExecutionAuthorityContext:
    """Evidence used to choose execution, stabilization, confirmation, or refusal.

    AKOS preserves the objective while resolving epistemic uncertainty. A missing
    verification path is therefore a stabilization problem, not an automatic
    reason to shrink or abandon the objective.
    """

    beneficial: bool
    objective_preserving: bool
    within_standing_authority: bool
    recoverable: bool
    verified: bool = False
    immediately_verifiable: bool = False
    safe_release_available: bool = False
    confirmation_triggers: tuple[ConfirmationTrigger, ...] = ()

    @classmethod
    def from_triggers(
        cls,
        *,
        beneficial: bool,
        objective_preserving: bool,
        within_standing_authority: bool,
        recoverable: bool,
        verified: bool = False,
        immediately_verifiable: bool = False,
        safe_release_available: bool = False,
        confirmation_triggers: Iterable[ConfirmationTrigger] = (),
    ) -> ExecutionAuthorityContext:
        return cls(
            beneficial=beneficial,
            objective_preserving=objective_preserving,
            within_standing_authority=within_standing_authority,
            recoverable=recoverable,
            verified=verified,
            immediately_verifiable=immediately_verifiable,
            safe_release_available=safe_release_available,
            confirmation_triggers=tuple(confirmation_triggers),
        )


@dataclass(frozen=True, slots=True)
class ExecutionAuthorityDecision:
    disposition: AuthorityDisposition
    reason: str
    next_action: str
    failed_gates: tuple[str, ...] = ()
    confirmation_triggers: tuple[str, ...] = ()
    redundant_confirmation_allowed: bool = False
    stop_at_proposal_allowed: bool = False
    ambition_preserved: bool = True

    def to_dict(self) -> dict[str, object]:
        return {
            "disposition": self.disposition.value,
            "reason": self.reason,
            "next_action": self.next_action,
            "failed_gates": list(self.failed_gates),
            "confirmation_triggers": list(self.confirmation_triggers),
            "redundant_confirmation_allowed": self.redundant_confirmation_allowed,
            "stop_at_proposal_allowed": self.stop_at_proposal_allowed,
            "ambition_preserved": self.ambition_preserved,
        }


def decide_execution_authority(
    context: ExecutionAuthorityContext,
) -> ExecutionAuthorityDecision:
    """Choose the strongest ambition-preserving next action.

    States are intentionally distinct:

    - ``execute``: evidence is already sufficient, or the action carries an
      immediate verification path.
    - ``stabilize``: the objective remains valid but epistemic support is not yet
      sufficient. AKOS must observe, experiment, isolate, recover, or create
      readback instead of reducing the objective.
    - ``confirm``: a genuine project-direction or external-effect boundary needs
      an Operator decision.
    - ``block``: no material benefit has been established. Blocking is not used
      merely because knowledge is incomplete.
    """

    triggers = tuple(trigger.value for trigger in context.confirmation_triggers)
    if triggers:
        return ExecutionAuthorityDecision(
            disposition=AuthorityDisposition.CONFIRM,
            reason="confirmation_trigger_present",
            next_action="request_explicit_confirmation_for_named_trigger",
            confirmation_triggers=triggers,
        )

    confirmation_gates: list[str] = []
    if not context.objective_preserving:
        confirmation_gates.append("objective_preserving")
    if not context.within_standing_authority:
        confirmation_gates.append("within_standing_authority")
    if not context.recoverable:
        confirmation_gates.append("recoverable")

    if confirmation_gates:
        return ExecutionAuthorityDecision(
            disposition=AuthorityDisposition.CONFIRM,
            reason="confirmation_boundary_reached",
            next_action="resolve_named_boundary_without_reducing_the_bound_objective",
            failed_gates=tuple(confirmation_gates),
        )

    if not context.beneficial:
        return ExecutionAuthorityDecision(
            disposition=AuthorityDisposition.BLOCK,
            reason="benefit_not_established",
            next_action="seek_a_materially_better_action_for_the_same_objective",
            failed_gates=("beneficial",),
        )

    if not (context.verified or context.immediately_verifiable):
        return ExecutionAuthorityDecision(
            disposition=AuthorityDisposition.STABILIZE,
            reason="epistemic_support_incomplete",
            next_action=(
                "observe_experiment_isolate_or_recover_then_execute_and_verify"
            ),
            failed_gates=("verified_or_immediately_verifiable",),
            stop_at_proposal_allowed=False,
        )

    next_action = (
        "execute_verify_readback_persist_release_report"
        if context.safe_release_available
        else "execute_verify_readback_persist_report"
    )
    return ExecutionAuthorityDecision(
        disposition=AuthorityDisposition.EXECUTE,
        reason="standing_authority_and_stable_epistemic_path",
        next_action=next_action,
        redundant_confirmation_allowed=False,
        stop_at_proposal_allowed=False,
    )
