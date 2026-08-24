from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Iterable, Sequence


class EpistemicState(str, Enum):
    """Truth-state vocabulary for propositions without collapsing uncertainty."""

    UNKNOWN = "unknown"
    HYPOTHESIZED = "hypothesized"
    INFERRED = "inferred"
    OBSERVED = "observed"
    CORROBORATED = "corroborated"
    DISPUTED = "disputed"
    CONTRADICTED = "contradicted"
    VERIFIED = "verified"


class EvidencePolarity(str, Enum):
    SUPPORTS = "supports"
    CONTRADICTS = "contradicts"
    CONTEXT = "context"


class EpistemicSourceKind(str, Enum):
    OPERATOR_FIRSTHAND = "operator_firsthand"
    PRIMARY_ARTIFACT = "primary_artifact"
    PROVIDER_READBACK = "provider_readback"
    EXECUTION_RECEIPT = "execution_receipt"
    INDEPENDENT_WITNESS = "independent_witness"
    DERIVATIVE_SUMMARY = "derivative_summary"
    MODEL_INFERENCE = "model_inference"


@dataclass(frozen=True)
class Proposition:
    proposition_id: str
    text: str
    hypothesis: bool = False

    def __post_init__(self) -> None:
        if not self.proposition_id.strip():
            raise ValueError("proposition_id must not be blank")
        if not self.text.strip():
            raise ValueError("proposition text must not be blank")


@dataclass(frozen=True)
class EvidenceItem:
    """One provenance-preserving evidence item for or against a proposition.

    ``independence_key`` identifies an underlying source lineage. Mirrors, repeated
    exports, summaries, or repeated observations of the same underlying source must
    share a key so duplication cannot masquerade as corroboration.

    ``verification`` means the item directly verifies the proposition at the scope it
    claims. Integrity of the evidence object and truth of the proposition remain
    separate concerns.
    """

    evidence_id: str
    source_ref: str
    source_kind: EpistemicSourceKind
    polarity: EvidencePolarity
    independence_key: str
    directness: float
    reliability: float
    verification: bool = False
    integrity_verified: bool = False
    note: str = ""
    observed_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def __post_init__(self) -> None:
        required = {
            "evidence_id": self.evidence_id,
            "source_ref": self.source_ref,
            "independence_key": self.independence_key,
        }
        missing = [name for name, value in required.items() if not value.strip()]
        if missing:
            raise ValueError("evidence item is missing: " + ", ".join(missing))
        for name, value in (
            ("directness", self.directness),
            ("reliability", self.reliability),
        ):
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0 and 1")
        if self.verification and self.polarity == EvidencePolarity.CONTEXT:
            raise ValueError("context-only evidence cannot directly verify a proposition")

    @property
    def weight(self) -> float:
        # Integrity proves that the evidence object is the one observed, not that the
        # proposition is true. It may reduce trust when absent but cannot independently
        # promote truth state.
        integrity_factor = 1.0 if self.integrity_verified else 0.9
        return round(self.directness * self.reliability * integrity_factor, 6)


@dataclass(frozen=True)
class EpistemicAssessment:
    proposition: Proposition
    state: EpistemicState
    confidence: float
    support_weight: float
    contradiction_weight: float
    independent_support_count: int
    independent_contradiction_count: int
    evidence_refs: tuple[str, ...]
    unresolved_conflicts: tuple[str, ...]
    reasons: tuple[str, ...]
    next_probe: tuple[str, ...]

    @property
    def is_resolved(self) -> bool:
        return self.state in {EpistemicState.VERIFIED, EpistemicState.CONTRADICTED}

    @property
    def can_be_stated_as_verified(self) -> bool:
        return self.state == EpistemicState.VERIFIED


class EliteEpistemologyEngine:
    """Deterministic evidence synthesis that preserves provenance and uncertainty."""

    def assess(
        self,
        proposition: Proposition,
        evidence: Sequence[EvidenceItem] | Iterable[EvidenceItem] = (),
    ) -> EpistemicAssessment:
        items = tuple(evidence)
        if not items:
            state = (
                EpistemicState.HYPOTHESIZED
                if proposition.hypothesis
                else EpistemicState.UNKNOWN
            )
            return EpistemicAssessment(
                proposition=proposition,
                state=state,
                confidence=0.0,
                support_weight=0.0,
                contradiction_weight=0.0,
                independent_support_count=0,
                independent_contradiction_count=0,
                evidence_refs=(),
                unresolved_conflicts=(),
                reasons=(
                    "no evidence has been bound to the proposition",
                    "unknown is not false and absence of retrieval is not evidence of absence",
                ),
                next_probe=(
                    "acquire a primary source, direct observation, or executable readback",
                ),
            )

        support_groups = self._best_by_independence(items, EvidencePolarity.SUPPORTS)
        contradiction_groups = self._best_by_independence(
            items, EvidencePolarity.CONTRADICTS
        )
        support_weight = round(sum(item.weight for item in support_groups.values()), 6)
        contradiction_weight = round(
            sum(item.weight for item in contradiction_groups.values()), 6
        )
        support_count = len(support_groups)
        contradiction_count = len(contradiction_groups)

        verified_support = any(
            item.verification and item.integrity_verified and item.directness >= 0.8
            for item in support_groups.values()
        )
        verified_contradiction = any(
            item.verification and item.integrity_verified and item.directness >= 0.8
            for item in contradiction_groups.values()
        )
        direct_support = any(item.directness >= 0.8 for item in support_groups.values())
        inferential_support = any(
            item.source_kind == EpistemicSourceKind.MODEL_INFERENCE
            or item.directness < 0.5
            for item in support_groups.values()
        )

        reasons: list[str] = []
        conflicts: list[str] = []
        next_probe: list[str] = []

        if support_count and contradiction_count:
            state = EpistemicState.DISPUTED
            reasons.append("material support and contradiction both remain live")
            conflicts.extend(
                f"{item.evidence_id}:{item.source_ref}"
                for item in contradiction_groups.values()
            )
            next_probe.append(
                "resolve the conflict with the most direct native source, provider "
                "readback, or reproducible execution"
            )
        elif contradiction_count:
            state = (
                EpistemicState.CONTRADICTED
                if verified_contradiction or contradiction_weight >= 0.75
                else EpistemicState.DISPUTED
            )
            reasons.append("the available evidence weighs against the proposition")
            if state == EpistemicState.DISPUTED:
                next_probe.append(
                    "seek a primary contradiction source or direct reproducer before "
                    "final rejection"
                )
        elif verified_support:
            state = EpistemicState.VERIFIED
            reasons.append(
                "direct verification evidence is integrity-bound and no contradiction is live"
            )
        elif support_count >= 2:
            state = EpistemicState.CORROBORATED
            reasons.append("multiple independent source lineages support the proposition")
            next_probe.append(
                "obtain direct execution/readback proof if the proposition will be "
                "promoted to verified"
            )
        elif direct_support:
            state = EpistemicState.OBSERVED
            reasons.append("a direct source supports the proposition")
            next_probe.append("seek an independent source or direct verification path")
        elif inferential_support:
            state = EpistemicState.INFERRED
            reasons.append("support is inferential or indirect rather than directly observed")
            next_probe.append(
                "test the inference against a primary source or executable observation"
            )
        else:
            state = EpistemicState.OBSERVED
            reasons.append(
                "support exists but has not reached independent corroboration or verification"
            )
            next_probe.append("seek independent corroboration")

        confidence = self._confidence(support_weight, contradiction_weight, state)
        raw_support_count = sum(
            item.polarity == EvidencePolarity.SUPPORTS for item in items
        )
        raw_contradiction_count = sum(
            item.polarity == EvidencePolarity.CONTRADICTS for item in items
        )
        if support_count < raw_support_count:
            reasons.append(
                "duplicate source lineage was collapsed and did not inflate corroboration"
            )
        if contradiction_count < raw_contradiction_count:
            reasons.append(
                "duplicate contradiction lineage was collapsed and did not inflate opposition"
            )

        evidence_refs = tuple(dict.fromkeys(item.source_ref for item in items))
        return EpistemicAssessment(
            proposition=proposition,
            state=state,
            confidence=confidence,
            support_weight=support_weight,
            contradiction_weight=contradiction_weight,
            independent_support_count=support_count,
            independent_contradiction_count=contradiction_count,
            evidence_refs=evidence_refs,
            unresolved_conflicts=tuple(conflicts),
            reasons=tuple(reasons),
            next_probe=tuple(next_probe),
        )

    @staticmethod
    def _best_by_independence(
        items: Sequence[EvidenceItem], polarity: EvidencePolarity
    ) -> dict[str, EvidenceItem]:
        grouped: dict[str, EvidenceItem] = {}
        for item in items:
            if item.polarity != polarity:
                continue
            current = grouped.get(item.independence_key)
            if current is None or item.weight > current.weight:
                grouped[item.independence_key] = item
        return grouped

    @staticmethod
    def _confidence(
        support_weight: float,
        contradiction_weight: float,
        state: EpistemicState,
    ) -> float:
        if state in {EpistemicState.UNKNOWN, EpistemicState.HYPOTHESIZED}:
            return 0.0
        total = support_weight + contradiction_weight
        if total <= 0:
            return 0.0
        if state == EpistemicState.DISPUTED:
            # Confidence here means confidence in the proposition, not confidence that
            # a dispute exists. Contradiction therefore directly reduces it.
            return round(support_weight / total, 4)
        if state == EpistemicState.CONTRADICTED:
            return round(
                max(
                    0.0,
                    1.0 - contradiction_weight / max(1.0, contradiction_weight),
                ),
                4,
            )
        base = min(1.0, support_weight / max(1.0, support_weight))
        state_floor = {
            EpistemicState.INFERRED: 0.35,
            EpistemicState.OBSERVED: 0.55,
            EpistemicState.CORROBORATED: 0.75,
            EpistemicState.VERIFIED: 0.9,
        }.get(state, 0.0)
        return round(max(state_floor, base), 4)
