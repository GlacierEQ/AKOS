from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from hashlib import sha256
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


def _intent_digest(goal: str, expected_outcome: str) -> str:
    payload = json.dumps(
        {
            "expected_outcome": expected_outcome.strip(),
            "goal": goal.strip(),
        },
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return sha256(payload).hexdigest()


@dataclass(frozen=True)
class OperatorIntentBinding:
    """Immutable intake binding for the operator objective used by the runtime."""

    intent_id: str
    source_ref: str
    goal: str
    expected_outcome: str
    content_hash: str
    bound_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @classmethod
    def bind(
        cls,
        *,
        intent_id: str,
        source_ref: str,
        goal: str,
        expected_outcome: str,
    ) -> OperatorIntentBinding:
        return cls(
            intent_id=intent_id.strip(),
            source_ref=source_ref.strip(),
            goal=goal.strip(),
            expected_outcome=expected_outcome.strip(),
            content_hash=_intent_digest(goal, expected_outcome),
        )

    @property
    def evidence_ref(self) -> str:
        return f"intent:{self.content_hash}"

    def validation_error(self) -> str | None:
        required = {
            "intent_id": self.intent_id,
            "source_ref": self.source_ref,
            "goal": self.goal,
            "expected_outcome": self.expected_outcome,
        }
        missing = [name for name, value in required.items() if not value.strip()]
        if missing:
            return "operator intent binding is missing: " + ", ".join(missing)
        if self.content_hash != _intent_digest(self.goal, self.expected_outcome):
            return "operator intent binding content hash does not match bound objective"
        return None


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
    intent_binding: OperatorIntentBinding
    operator_authorized: bool = True
    explicit_approval: bool = False
    requires_persistence: bool = True
    requires_verification: bool = True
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

    def intent_binding_error(self) -> str | None:
        binding_error = self.intent_binding.validation_error()
        if binding_error:
            return binding_error
        if self.goal.strip() != self.intent_binding.goal:
            return "work goal differs from immutable operator intent binding"
        if self.expected_outcome.strip() != self.intent_binding.expected_outcome:
            return "expected outcome differs from immutable operator intent binding"
        if self.objective_changed_by_system:
            return "system-authored objective change is not operator-authorized"
        return None


@dataclass(frozen=True)
class ProgressDelta:
    """Observed before/after advancement tied to authoritative provider evidence."""

    dimension: str
    description: str
    before_state_ref: str
    after_state_ref: str
    provider_receipt: str

    def blockers(self, authoritative_refs: frozenset[str]) -> tuple[str, ...]:
        blockers: list[str] = []
        required = {
            "dimension": self.dimension,
            "description": self.description,
            "before_state_ref": self.before_state_ref,
            "after_state_ref": self.after_state_ref,
            "provider_receipt": self.provider_receipt,
        }
        for name, value in required.items():
            if not value.strip():
                blockers.append(f"progress_delta_{name}_missing")
        if self.before_state_ref.strip() == self.after_state_ref.strip():
            blockers.append("progress_delta_before_after_identical")
        if self.provider_receipt not in authoritative_refs:
            blockers.append("progress_delta_provider_receipt_not_authoritative")
        return tuple(blockers)


@dataclass(frozen=True)
class QualityCriterionAssessment:
    """Evidence-bound assessment of one top-tier engineering dimension."""

    disposition: QualityDisposition
    evidence_refs: tuple[str, ...]
    rationale: str | None = None

    def blockers(
        self,
        criterion: str,
        authoritative_refs: frozenset[str],
    ) -> tuple[str, ...]:
        blockers: list[str] = []
        if self.disposition == QualityDisposition.FAIL:
            blockers.append(f"quality_criterion_failed:{criterion}")
            return tuple(blockers)

        if not self.evidence_refs or any(not ref.strip() for ref in self.evidence_refs):
            blockers.append(f"quality_evidence_missing:{criterion}")
        elif not authoritative_refs.intersection(self.evidence_refs):
            blockers.append(f"quality_evidence_not_authoritative:{criterion}")

        if self.disposition == QualityDisposition.NOT_APPLICABLE:
            if not self.rationale or not self.rationale.strip():
                blockers.append(f"not_applicable_reason_missing:{criterion}")
        elif self.disposition != QualityDisposition.PASS:
            blockers.append(f"quality_criterion_invalid:{criterion}")
        return tuple(blockers)


@dataclass(frozen=True)
class AdvanceReceipt:
    """Revisioned proof that a mutation advanced the bound objective at top-tier quality."""

    revision: int
    intent_hash: str
    progress_delta: tuple[ProgressDelta, ...]
    quality_level: QualityLevel
    criteria: Mapping[str, QualityCriterionAssessment]
    validation_receipt: str
    evidence_refs: tuple[str, ...]
    prior_gains_preserved: bool = True
    quality_ceiling_assessed: bool = True
    known_stronger_path_ignored: bool = False
    known_blockers: tuple[str, ...] = ()

    def blockers(
        self,
        *,
        expected_intent_hash: str,
        expected_validation_receipt: str,
        authoritative_refs: frozenset[str],
    ) -> tuple[str, ...]:
        blockers: list[str] = []

        if self.revision < 1:
            blockers.append("advance_revision_invalid")
        if self.intent_hash != expected_intent_hash:
            blockers.append("operator_intent_binding_mismatch")
        if not self.prior_gains_preserved:
            blockers.append("prior_verified_gains_not_preserved")
        if not self.progress_delta:
            blockers.append("positive_forward_progress_delta_missing")
        if self.quality_level != QualityLevel.TOP_TIER:
            blockers.append("quality_level_below_top_tier")
        if not self.quality_ceiling_assessed:
            blockers.append("quality_ceiling_not_assessed")
        if self.known_stronger_path_ignored:
            blockers.append("known_stronger_feasible_path_ignored")
        if self.validation_receipt != expected_validation_receipt:
            blockers.append("validation_receipt_mismatch")
        if self.validation_receipt not in authoritative_refs:
            blockers.append("validation_receipt_not_authoritative")
        if not self.evidence_refs or any(not ref.strip() for ref in self.evidence_refs):
            blockers.append("excellence_evidence_missing")
        elif self.validation_receipt not in self.evidence_refs:
            blockers.append("authoritative_validation_evidence_missing")
        if self.known_blockers:
            blockers.append("material_quality_blocker_unresolved")

        for delta in self.progress_delta:
            blockers.extend(delta.blockers(authoritative_refs))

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
            blockers.extend(self.criteria[name].blockers(name, authoritative_refs))

        return tuple(dict.fromkeys(blockers))

    def is_top_tier(
        self,
        *,
        expected_intent_hash: str,
        expected_validation_receipt: str,
        authoritative_refs: frozenset[str],
    ) -> bool:
        return not self.blockers(
            expected_intent_hash=expected_intent_hash,
            expected_validation_receipt=expected_validation_receipt,
            authoritative_refs=authoritative_refs,
        )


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
    advance_receipts: list[AdvanceReceipt] = field(default_factory=list)

    @property
    def advance_receipt(self) -> AdvanceReceipt | None:
        return self.advance_receipts[-1] if self.advance_receipts else None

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
        expected_revision = 1 if not self.advance_receipts else self.advance_receipts[-1].revision + 1
        if receipt.revision != expected_revision:
            raise ValueError(
                f"advance receipt revision must be {expected_revision}, got {receipt.revision}"
            )
        self.advance_receipts.append(receipt)

    def has_verified_execution(self) -> bool:
        receipt = self.phase_receipts.get(PipelinePhase.VALIDATE)
        return bool(receipt and receipt.verified and receipt.provider_receipt)

    def validation_provider_receipt(self) -> str | None:
        receipt = self.phase_receipts.get(PipelinePhase.VALIDATE)
        return receipt.provider_receipt if receipt else None

    def authoritative_evidence_refs(self) -> frozenset[str]:
        refs = {self.work.intent_binding.evidence_ref}
        for phase in (PipelinePhase.EXECUTE, PipelinePhase.VALIDATE):
            receipt = self.phase_receipts.get(phase)
            if receipt is None:
                continue
            if receipt.provider_receipt:
                refs.add(receipt.provider_receipt)
            if receipt.content_hash:
                refs.add(f"sha256:{receipt.content_hash}")
        return frozenset(refs)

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

        intent_error = record.work.intent_binding_error()
        if intent_error:
            return Decision(
                state=DecisionState.BLOCKED,
                reason="operator_authority_violation",
                exact_blocker=intent_error,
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
                exact_blocker="a target-system write was claimed without a provider receipt",
            )

        mutation_requires_verification = record.work.operation in WRITE_OPERATIONS
        if (
            mutation_requires_verification or record.work.requires_verification
        ) and not record.has_verified_execution():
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
                        "record evidence-bound before/after progress and TOP_TIER quality "
                        "proof before persistence or completion"
                    ),
                )

            validation_receipt = record.validation_provider_receipt()
            if validation_receipt is None:
                return Decision(
                    state=DecisionState.EXECUTE,
                    reason="verification_required",
                    capability=capability.name,
                    next_action="record authoritative validation before evaluating advance",
                )

            blockers = advance.blockers(
                expected_intent_hash=record.work.intent_binding.content_hash,
                expected_validation_receipt=validation_receipt,
                authoritative_refs=record.authoritative_evidence_refs(),
            )
            if blockers:
                if "operator_intent_binding_mismatch" in blockers:
                    return Decision(
                        state=DecisionState.BLOCKED,
                        reason="operator_authority_violation",
                        capability=capability.name,
                        exact_blocker=(
                            "advance receipt does not bind to immutable operator intent"
                        ),
                    )
                return Decision(
                    state=DecisionState.EXECUTE,
                    reason="progress_or_excellence_below_top_tier",
                    capability=capability.name,
                    next_action=(
                        "continue engineering and append a corrected advance receipt until "
                        "the TOP_TIER contract passes: " + "; ".join(blockers)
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

        completion_reason = (
            "progress_top_tier_excellence_verified_and_persisted"
            if record.work.requires_persistence
            else "progress_top_tier_excellence_verified"
        )
        return Decision(
            state=DecisionState.COMPLETE,
            reason=completion_reason,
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


def _serialize_advance(receipt: AdvanceReceipt) -> Mapping[str, object]:
    return {
        "revision": receipt.revision,
        "intent_hash": receipt.intent_hash,
        "progress_delta": [
            {
                "dimension": delta.dimension,
                "description": delta.description,
                "before_state_ref": delta.before_state_ref,
                "after_state_ref": delta.after_state_ref,
                "provider_receipt": delta.provider_receipt,
            }
            for delta in receipt.progress_delta
        ],
        "quality_level": receipt.quality_level.value,
        "criteria": {
            name: {
                "disposition": assessment.disposition.value,
                "rationale": assessment.rationale,
                "evidence_refs": list(assessment.evidence_refs),
            }
            for name, assessment in receipt.criteria.items()
        },
        "validation_receipt": receipt.validation_receipt,
        "evidence_refs": list(receipt.evidence_refs),
        "prior_gains_preserved": receipt.prior_gains_preserved,
        "quality_ceiling_assessed": receipt.quality_ceiling_assessed,
        "known_stronger_path_ignored": receipt.known_stronger_path_ignored,
        "known_blockers": list(receipt.known_blockers),
    }


def completion_summary(
    record: CognitionRecord,
    decision: Decision,
) -> Mapping[str, object]:
    """Return the machine-readable operator summary without promoting unsupported state."""
    advance = record.advance_receipt
    return {
        "work_id": record.work.work_id,
        "state": decision.state.value,
        "completed": decision.state == DecisionState.COMPLETE,
        "reason": decision.reason,
        "capability": decision.capability,
        "next_action": decision.next_action,
        "exact_blocker": decision.exact_blocker,
        "operator_intent": {
            "intent_id": record.work.intent_binding.intent_id,
            "source_ref": record.work.intent_binding.source_ref,
            "content_hash": record.work.intent_binding.content_hash,
            "preserved": record.work.intent_binding_error() is None,
        },
        "advance": None if advance is None else _serialize_advance(advance),
        "advance_history": [
            _serialize_advance(receipt) for receipt in record.advance_receipts
        ],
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
