from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Iterable, Mapping, Sequence


class EvidenceClass(str, Enum):
    VERIFIED_FACT = "verified_fact"
    ARCHITECT_ASSERTION = "architect_assertion"
    CORROBORATED_ASSERTION = "corroborated_assertion"
    RECORD_CONTROLLED_ALLEGATION = "record_controlled_allegation"
    ADVERSE_DOCUMENTARY_CONTRADICTION = "adverse_documentary_contradiction"
    MISSING_REQUIRED_RECORD = "missing_required_record"
    INFERENCE = "inference"
    DISPUTED_ACTOR_NARRATIVE = "disputed_actor_narrative"


class OperationClass(str, Enum):
    READ = "read"
    ANALYZE = "analyze"
    MUTATE_REVERSIBLE = "mutate_reversible"
    MUTATE_IRREVERSIBLE = "mutate_irreversible"
    EXTERNAL_SEND = "external_send"
    LEGAL_FILE = "legal_file"


class PipelinePhase(str, Enum):
    INTAKE = "intake"
    BIND = "bind"
    ROUTE = "route"
    EXECUTE = "execute"
    VALIDATE = "validate"
    REVIEW = "review"
    RELEASE = "release"
    LEDGER = "ledger"
    HANDOFF = "handoff"


class ArtifactStage(str, Enum):
    LOCATED = "located"
    ACQUIRED = "acquired"
    HASHED = "hashed"
    PRESERVED = "preserved"
    PARSED = "parsed"
    CLASSIFIED = "classified"
    CORRELATED = "correlated"
    DRAFTED = "drafted"
    VERIFIED = "verified"
    PACKAGED = "packaged"
    STORED = "stored"
    LOGGED = "logged"
    READY_FOR_USE = "ready_for_use"


class DecisionState(str, Enum):
    EXECUTE = "execute"
    BLOCKED = "blocked"
    COMPLETE = "complete"


class SourceKind(str, Enum):
    PRIVATE_CONNECTED = "private_connected"
    CONVERSATION_FILE = "conversation_file"
    PUBLIC_FRESH = "public_fresh"
    STATIC_GENERAL = "static_general"
    LOCAL_RUNTIME = "local_runtime"


class QualityLevel(str, Enum):
    BASELINE = "baseline"
    TOP_TIER = "top_tier"


class QualityDisposition(str, Enum):
    PASS = "pass"
    NOT_APPLICABLE = "not_applicable"
    FAIL = "fail"


SENSITIVE_OPERATIONS = {
    OperationClass.MUTATE_IRREVERSIBLE,
    OperationClass.EXTERNAL_SEND,
    OperationClass.LEGAL_FILE,
}

WRITE_OPERATIONS = {
    OperationClass.MUTATE_REVERSIBLE,
    OperationClass.MUTATE_IRREVERSIBLE,
    OperationClass.EXTERNAL_SEND,
    OperationClass.LEGAL_FILE,
}

PIPELINE_ORDER = {phase: index for index, phase in enumerate(PipelinePhase)}
ARTIFACT_ORDER = {stage: index for index, stage in enumerate(ArtifactStage)}

TOP_TIER_QUALITY_CRITERIA = frozenset(
    {
        "architecture",
        "correctness",
        "maintainability",
        "failure_handling",
        "security",
        "testing",
        "integration",
        "documentation",
        "operational_completeness",
    }
)


@dataclass(frozen=True)
class Claim:
    text: str
    evidence_class: EvidenceClass
    source_ref: str | None = None
    actor: str | None = None
    recorded_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def is_active_allegation(self) -> bool:
        return self.evidence_class in {
            EvidenceClass.ARCHITECT_ASSERTION,
            EvidenceClass.CORROBORATED_ASSERTION,
            EvidenceClass.RECORD_CONTROLLED_ALLEGATION,
            EvidenceClass.ADVERSE_DOCUMENTARY_CONTRADICTION,
            EvidenceClass.MISSING_REQUIRED_RECORD,
        }

    @property
    def is_verified(self) -> bool:
        return self.evidence_class == EvidenceClass.VERIFIED_FACT


@dataclass(frozen=True)
class Capability:
    name: str
    systems: frozenset[str]
    operations: frozenset[OperationClass]
    source_kinds: frozenset[SourceKind] = frozenset(SourceKind)
    connected: bool = True
    authenticated: bool = True
    verification_supported: bool = True
    persistence_supported: bool = True
    authoritative_for: frozenset[str] = frozenset()

    def supports(self, target_system: str, operation: OperationClass) -> bool:
        return (
            self.connected
            and self.authenticated
            and operation in self.operations
            and (target_system in self.systems or "*" in self.systems)
        )

    def score(
        self,
        *,
        target_system: str,
        operation: OperationClass,
        source_kind: SourceKind,
    ) -> int:
        if not self.supports(target_system, operation):
            return -1

        score = 100
        if source_kind in self.source_kinds:
            score += 20
        if target_system in self.authoritative_for:
            score += 30
        if self.verification_supported:
            score += 10
        if self.persistence_supported:
            score += 10
        return score


@dataclass(frozen=True)
class WorkItem:
    work_id: str
    goal: str
    target_system: str
    operation: OperationClass
    source_kind: SourceKind
    expected_outcome: str
    operator_authorized: bool = True
    explicit_approval: bool = False
    requires_persistence: bool = True
    requires_verification: bool = True
    operator_intent_preserved: bool = True
    objective_changed_by_system: bool = False

    def validate(self) -> None:
        fields = {
            "work_id": self.work_id,
            "goal": self.goal,
            "target_system": self.target_system,
            "expected_outcome": self.expected_outcome,
        }
        missing = [name for name, value in fields.items() if not value.strip()]
        if missing:
            raise ValueError(f"missing required work fields: {', '.join(missing)}")


@dataclass(frozen=True)
class AdvanceReceipt:
    """Proof that a mutation created progress at the required quality ceiling."""

    progress_delta: tuple[str, ...]
    quality_level: QualityLevel
    criteria: Mapping[str, QualityDisposition]
    evidence_refs: tuple[str, ...]
    operator_intent_preserved: bool = True
    prior_gains_preserved: bool = True
    quality_ceiling_assessed: bool = True
    known_stronger_path_ignored: bool = False
    known_blockers: tuple[str, ...] = ()

    def blockers(self) -> tuple[str, ...]:
        blockers: list[str] = []

        if not self.operator_intent_preserved:
            blockers.append("operator_intent_not_preserved")
        if not self.prior_gains_preserved:
            blockers.append("prior_verified_gains_not_preserved")
        if not self.progress_delta or any(not item.strip() for item in self.progress_delta):
            blockers.append("positive_forward_progress_delta_missing")
        if self.quality_level != QualityLevel.TOP_TIER:
            blockers.append("quality_level_below_top_tier")
        if not self.quality_ceiling_assessed:
            blockers.append("quality_ceiling_not_assessed")
        if self.known_stronger_path_ignored:
            blockers.append("known_stronger_feasible_path_ignored")
        if not self.evidence_refs or any(not item.strip() for item in self.evidence_refs):
            blockers.append("excellence_evidence_missing")
        if self.known_blockers:
            blockers.append("material_quality_blocker_unresolved")

        missing_criteria = TOP_TIER_QUALITY_CRITERIA - set(self.criteria)
        if missing_criteria:
            blockers.append(
                "quality_criteria_missing:" + ",".join(sorted(missing_criteria))
            )

        unknown_criteria = set(self.criteria) - TOP_TIER_QUALITY_CRITERIA
        if unknown_criteria:
            blockers.append(
                "quality_criteria_unknown:" + ",".join(sorted(unknown_criteria))
            )

        for name in sorted(TOP_TIER_QUALITY_CRITERIA & set(self.criteria)):
            disposition = self.criteria[name]
            if disposition == QualityDisposition.FAIL:
                blockers.append(f"quality_criterion_failed:{name}")
            elif disposition == QualityDisposition.NOT_APPLICABLE:
                reason_prefix = f"not_applicable:{name}:"
                has_reason = any(
                    reference.startswith(reason_prefix)
                    and reference[len(reason_prefix) :].strip()
                    for reference in self.evidence_refs
                )
                if not has_reason:
                    blockers.append(f"not_applicable_reason_missing:{name}")
            elif disposition != QualityDisposition.PASS:
                blockers.append(f"quality_criterion_invalid:{name}")

        return tuple(blockers)

    def is_top_tier(self) -> bool:
        return not self.blockers()


@dataclass(frozen=True)
class PhaseReceipt:
    phase: PipelinePhase
    actor: str
    target: str
    result: str
    source: str | None = None
    artifact: str | None = None
    provider_receipt: str | None = None
    content_hash: str | None = None
    verified: bool = False
    persisted: bool = False
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass(frozen=True)
class ArtifactReceipt:
    stage: ArtifactStage
    artifact_id: str
    result: str
    content_hash: str | None = None
    location: str | None = None
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


@dataclass(frozen=True)
class Decision:
    state: DecisionState
    reason: str
    next_action: str | None = None
    capability: str | None = None
    exact_blocker: str | None = None


@dataclass
class CognitionRecord:
    work: WorkItem
    claims: list[Claim] = field(default_factory=list)
    phase_receipts: dict[PipelinePhase, PhaseReceipt] = field(default_factory=dict)
    artifact_receipts: dict[ArtifactStage, ArtifactReceipt] = field(default_factory=dict)
    advance_receipt: AdvanceReceipt | None = None

    def register_claim(
        self,
        text: str,
        evidence_class: EvidenceClass,
        *,
        source_ref: str | None = None,
        actor: str | None = None,
    ) -> Claim:
        if not text.strip():
            raise ValueError("claim text must not be empty")
        claim = Claim(
            text=text.strip(),
            evidence_class=evidence_class,
            source_ref=source_ref,
            actor=actor,
        )
        self.claims.append(claim)
        return claim

    def record_phase(self, receipt: PhaseReceipt) -> None:
        if receipt.phase in self.phase_receipts:
            raise ValueError(f"phase already recorded: {receipt.phase.value}")

        prior = [PIPELINE_ORDER[phase] for phase in self.phase_receipts]
        if prior and PIPELINE_ORDER[receipt.phase] < max(prior):
            raise ValueError(
                f"pipeline regression: {receipt.phase.value} follows a later phase"
            )
        self.phase_receipts[receipt.phase] = receipt

    def record_artifact(self, receipt: ArtifactReceipt) -> None:
        if receipt.stage in self.artifact_receipts:
            raise ValueError(f"artifact stage already recorded: {receipt.stage.value}")

        prior = [ARTIFACT_ORDER[stage] for stage in self.artifact_receipts]
        if prior and ARTIFACT_ORDER[receipt.stage] < max(prior):
            raise ValueError(
                f"artifact regression: {receipt.stage.value} follows a later stage"
            )
        self.artifact_receipts[receipt.stage] = receipt

    def record_advance(self, receipt: AdvanceReceipt) -> None:
        if self.advance_receipt is not None:
            raise ValueError("advance receipt already recorded")
        self.advance_receipt = receipt

    def has_verified_execution(self) -> bool:
        receipt = self.phase_receipts.get(PipelinePhase.VALIDATE)
        return bool(receipt and receipt.verified and receipt.provider_receipt)

    def has_persisted_ledger(self) -> bool:
        ledger = self.phase_receipts.get(PipelinePhase.LEDGER)
        handoff = self.phase_receipts.get(PipelinePhase.HANDOFF)
        return bool(
            ledger
            and ledger.persisted
            and ledger.artifact
            and handoff
            and handoff.persisted
        )


class OperationalCognitionEngine:
    """Deterministic execution engine: progress, top-tier excellence, proof, governance."""

    def select_capability(
        self,
        work: WorkItem,
        capabilities: Iterable[Capability],
    ) -> Capability | None:
        ranked = sorted(
            capabilities,
            key=lambda capability: capability.score(
                target_system=work.target_system,
                operation=work.operation,
                source_kind=work.source_kind,
            ),
            reverse=True,
        )
        if not ranked:
            return None

        top = ranked[0]
        return top if top.score(
            target_system=work.target_system,
            operation=work.operation,
            source_kind=work.source_kind,
        ) >= 0 else None

    def decide(
        self,
        record: CognitionRecord,
        capabilities: Sequence[Capability],
    ) -> Decision:
        try:
            record.work.validate()
        except ValueError as exc:
            return Decision(
                state=DecisionState.BLOCKED,
                reason="invalid_work_item",
                exact_blocker=str(exc),
            )

        if (
            not record.work.operator_intent_preserved
            or record.work.objective_changed_by_system
        ):
            return Decision(
                state=DecisionState.BLOCKED,
                reason="operator_authority_violation",
                exact_blocker=(
                    "operator intent must control the objective; a model, agent, tool, "
                    "repository, gate, or generated artifact may not silently revise it"
                ),
            )

        capability = self.select_capability(record.work, capabilities)
        if capability is None:
            return Decision(
                state=DecisionState.BLOCKED,
                reason="no_usable_capability",
                exact_blocker=(
                    f"no connected authenticated capability supports "
                    f"{record.work.operation.value} on {record.work.target_system}"
                ),
            )

        if (
            record.work.operation in WRITE_OPERATIONS
            and not record.work.operator_authorized
        ):
            return Decision(
                state=DecisionState.BLOCKED,
                reason="write_not_authorized",
                capability=capability.name,
                exact_blocker="operator authorization is required for target-system mutation",
            )

        if (
            record.work.operation in SENSITIVE_OPERATIONS
            and not record.work.explicit_approval
        ):
            return Decision(
                state=DecisionState.BLOCKED,
                reason="explicit_approval_required",
                capability=capability.name,
                exact_blocker=(
                    f"explicit approval is required for "
                    f"{record.work.operation.value}"
                ),
            )

        execute = record.phase_receipts.get(PipelinePhase.EXECUTE)
        if execute is None:
            return Decision(
                state=DecisionState.EXECUTE,
                reason="target_action_not_yet_executed",
                capability=capability.name,
                next_action=(
                    f"use {capability.name} to perform the strongest coherent target-system "
                    f"action that advances the operator objective toward: "
                    f"{record.work.expected_outcome}"
                ),
            )

        if record.work.operation in WRITE_OPERATIONS and not execute.provider_receipt:
            return Decision(
                state=DecisionState.BLOCKED,
                reason="provider_receipt_missing",
                capability=capability.name,
                exact_blocker=(
                    "a target-system write was claimed without a provider receipt"
                ),
            )

        if record.work.requires_verification and not record.has_verified_execution():
            return Decision(
                state=DecisionState.EXECUTE,
                reason="verification_required",
                capability=capability.name,
                next_action=(
                    "verify the result in the authoritative target system and "
                    "record the provider receipt"
                ),
            )

        if record.work.operation in WRITE_OPERATIONS:
            advance = record.advance_receipt
            if advance is None:
                return Decision(
                    state=DecisionState.EXECUTE,
                    reason="progress_and_excellence_proof_required",
                    capability=capability.name,
                    next_action=(
                        "prove a positive forward delta and record TOP_TIER quality evidence "
                        "before persistence or completion"
                    ),
                )

            blockers = advance.blockers()
            if blockers:
                if "operator_intent_not_preserved" in blockers:
                    return Decision(
                        state=DecisionState.BLOCKED,
                        reason="operator_authority_violation",
                        capability=capability.name,
                        exact_blocker="advance receipt shows operator intent was not preserved",
                    )
                return Decision(
                    state=DecisionState.EXECUTE,
                    reason="progress_or_excellence_below_top_tier",
                    capability=capability.name,
                    next_action=(
                        "continue engineering until the forward delta and TOP_TIER quality "
                        "contract pass: " + "; ".join(blockers)
                    ),
                )

        if record.work.requires_persistence and not record.has_persisted_ledger():
            return Decision(
                state=DecisionState.EXECUTE,
                reason="persistence_required",
                capability=capability.name,
                next_action=(
                    "persist the execution receipt, artifact pointer, and handoff "
                    "without substituting bookkeeping for the completed advance"
                ),
            )

        return Decision(
            state=DecisionState.COMPLETE,
            reason="progress_top_tier_excellence_verified_and_persisted",
            capability=capability.name,
        )


def route_source(kind: SourceKind) -> str:
    """Return the source-selection rule for a request."""
    return {
        SourceKind.PRIVATE_CONNECTED: "connected_private_source",
        SourceKind.CONVERSATION_FILE: "files_surface",
        SourceKind.PUBLIC_FRESH: "current_public_web_or_primary_api",
        SourceKind.STATIC_GENERAL: "model_reasoning_or_primary_reference",
        SourceKind.LOCAL_RUNTIME: "container_or_repository_runtime",
    }[kind]


def completion_summary(
    record: CognitionRecord,
    decision: Decision,
) -> Mapping[str, object]:
    """Return the minimum machine-readable operator summary."""
    advance = record.advance_receipt
    return {
        "work_id": record.work.work_id,
        "state": decision.state.value,
        "completed": decision.state == DecisionState.COMPLETE,
        "reason": decision.reason,
        "capability": decision.capability,
        "next_action": decision.next_action,
        "exact_blocker": decision.exact_blocker,
        "operator_intent_preserved": record.work.operator_intent_preserved,
        "objective_changed_by_system": record.work.objective_changed_by_system,
        "advance": None
        if advance is None
        else {
            "progress_delta": list(advance.progress_delta),
            "quality_level": advance.quality_level.value,
            "quality_blockers": list(advance.blockers()),
            "operator_intent_preserved": advance.operator_intent_preserved,
            "prior_gains_preserved": advance.prior_gains_preserved,
            "quality_ceiling_assessed": advance.quality_ceiling_assessed,
            "known_stronger_path_ignored": advance.known_stronger_path_ignored,
            "evidence_refs": list(advance.evidence_refs),
        },
        "claims": [
            {
                "text": claim.text,
                "evidence_class": claim.evidence_class.value,
                "active_allegation": claim.is_active_allegation,
                "verified": claim.is_verified,
                "source_ref": claim.source_ref,
                "actor": claim.actor,
            }
            for claim in record.claims
        ],
        "phase_receipts": [
            receipt.phase.value for receipt in record.phase_receipts.values()
        ],
        "artifact_stages": [
            receipt.stage.value for receipt in record.artifact_receipts.values()
        ],
    }
