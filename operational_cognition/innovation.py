from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Iterable, Mapping


class FrontierMaturity(str, Enum):
    SECURITY = "security"
    STABLE = "stable"
    RELEASE_CANDIDATE = "release_candidate"
    PREVIEW = "preview"
    RESEARCH = "research"


class InnovationAction(str, Enum):
    IMPLEMENT = "implement"
    EXPERIMENT = "experiment"
    RECOVER = "recover"
    RECOVER_AND_SURPASS = "recover_and_surpass"
    HOLD = "hold"
    REJECT = "reject"


class TargetEffect(str, Enum):
    PRESERVE = "preserve"
    EXPAND = "expand"
    SHRINK = "shrink"


class RecoveryMode(str, Enum):
    NONE = "none"
    RECOVER = "recover"
    RECOVER_AND_SURPASS = "recover_and_surpass"
    IGNORE = "ignore"


_MATURITY_FACTOR = {
    FrontierMaturity.SECURITY: 1.00,
    FrontierMaturity.STABLE: 1.00,
    FrontierMaturity.RELEASE_CANDIDATE: 0.90,
    FrontierMaturity.PREVIEW: 0.78,
    FrontierMaturity.RESEARCH: 0.62,
}


@dataclass(frozen=True)
class GainVector:
    capability: float = 0.0
    performance: float = 0.0
    reliability: float = 0.0
    security: float = 0.0
    composability: float = 0.0
    reach: float = 0.0
    developer_velocity: float = 0.0
    observability: float = 0.0

    def validate(self) -> None:
        for name, value in self.as_dict().items():
            if not -1.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between -1.0 and 1.0")

    def as_dict(self) -> Mapping[str, float]:
        return {
            "capability": self.capability,
            "performance": self.performance,
            "reliability": self.reliability,
            "security": self.security,
            "composability": self.composability,
            "reach": self.reach,
            "developer_velocity": self.developer_velocity,
            "observability": self.observability,
        }


@dataclass(frozen=True)
class CounterengineeringState:
    contraction_detected: bool = False
    displaced_capability: float = 0.0
    lineage_value: float = 0.0
    ceiling_alignment: float = 0.0
    composition_leverage: float = 0.0
    recovery_confidence: float = 0.0
    surpass_potential: float = 0.0
    target_effect: TargetEffect = TargetEffect.PRESERVE
    recovery_mode: RecoveryMode = RecoveryMode.NONE
    real_constraint_requires_reduction: bool = False
    verification_defines_target: bool = False
    local_block_globalized: bool = False
    destroys_unique_lineage: bool = False

    def validate(self) -> None:
        for name in (
            "displaced_capability",
            "lineage_value",
            "ceiling_alignment",
            "composition_leverage",
            "recovery_confidence",
            "surpass_potential",
        ):
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"counterengineering.{name} must be between 0.0 and 1.0")

    def blockers(self) -> tuple[str, ...]:
        blockers: list[str] = []
        if self.target_effect is TargetEffect.SHRINK and not self.real_constraint_requires_reduction:
            blockers.append("artificial_target_shrink")
        if self.verification_defines_target:
            blockers.append("verification_scope_defines_target")
        if self.local_block_globalized:
            blockers.append("local_block_generalized_to_global")
        if self.destroys_unique_lineage:
            blockers.append("unique_lineage_value_destroyed")
        if self.contraction_detected and self.recovery_mode is RecoveryMode.IGNORE:
            blockers.append("known_contraction_ignored")
        return tuple(blockers)

    @property
    def recovery_value(self) -> float:
        return self.displaced_capability * max(self.lineage_value, self.recovery_confidence)

    @property
    def composition_recovery_value(self) -> float:
        return self.composition_leverage * self.surpass_potential

    @property
    def under_recovery_risk(self) -> float:
        if (
            self.contraction_detected
            and self.recovery_mode is RecoveryMode.RECOVER
            and self.surpass_potential > 0.5
        ):
            return self.surpass_potential
        return 0.0


@dataclass(frozen=True)
class FrontierCandidate:
    candidate_id: str
    technology: str
    target_boundary: str
    primary_source: str
    published_at: str
    summary: str
    gain: GainVector
    maturity: FrontierMaturity = FrontierMaturity.STABLE
    evidence_confidence: float = 1.0
    boundary_fit: float = 1.0
    implementation_cost: float = 0.0
    regression_risk: float = 0.0
    reversibility: float = 1.0
    novelty: float = 0.0
    already_present: bool = False
    counterengineering: CounterengineeringState = field(default_factory=CounterengineeringState)

    def validate(self) -> None:
        if not self.candidate_id.strip():
            raise ValueError("candidate_id must not be empty")
        if not self.technology.strip():
            raise ValueError("technology must not be empty")
        if not self.target_boundary.strip():
            raise ValueError("target_boundary must not be empty")
        if not self.primary_source.startswith("https://"):
            raise ValueError("primary_source must be an https URL")
        if not self.summary.strip():
            raise ValueError("summary must not be empty")
        datetime.fromisoformat(self.published_at.replace("Z", "+00:00"))
        self.gain.validate()
        self.counterengineering.validate()
        for name in (
            "evidence_confidence",
            "boundary_fit",
            "implementation_cost",
            "regression_risk",
            "reversibility",
            "novelty",
        ):
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0.0 and 1.0")


@dataclass(frozen=True)
class InnovationPolicy:
    gain_weights: Mapping[str, float] = field(
        default_factory=lambda: {
            "capability": 0.22,
            "performance": 0.16,
            "reliability": 0.14,
            "security": 0.14,
            "composability": 0.12,
            "reach": 0.10,
            "developer_velocity": 0.07,
            "observability": 0.05,
        }
    )
    minimum_confidence: float = 0.65
    minimum_boundary_fit: float = 0.60
    maximum_regression_risk: float = 0.55
    minimum_reversibility_for_preview: float = 0.70
    implementation_threshold: float = 0.36
    experiment_threshold: float = 0.18
    risk_penalty: float = 0.22
    cost_penalty: float = 0.04
    novelty_bonus: float = 0.10
    boundary_bonus: float = 0.18
    ceiling_bonus: float = 0.14
    recovery_bonus: float = 0.18
    recovery_composition_bonus: float = 0.12
    under_recovery_penalty: float = 0.10

    def validate(self) -> None:
        expected = set(GainVector().as_dict())
        if set(self.gain_weights) != expected:
            raise ValueError("gain_weights must define every gain dimension exactly once")
        if abs(sum(self.gain_weights.values()) - 1.0) > 1e-9:
            raise ValueError("gain_weights must sum to 1.0")
        if any(weight < 0 for weight in self.gain_weights.values()):
            raise ValueError("gain weights must be non-negative")
        for name in (
            "minimum_confidence",
            "minimum_boundary_fit",
            "maximum_regression_risk",
            "minimum_reversibility_for_preview",
            "ceiling_bonus",
            "recovery_bonus",
            "recovery_composition_bonus",
            "under_recovery_penalty",
        ):
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0.0 and 1.0")
        if self.cost_penalty >= self.boundary_bonus:
            raise ValueError("cost must not dominate boundary advantage")
        if self.cost_penalty >= self.novelty_bonus:
            raise ValueError("cost must not dominate innovation value")


@dataclass(frozen=True)
class RankedInnovation:
    candidate: FrontierCandidate
    score: float
    coherent: bool
    blockers: tuple[str, ...]
    recovery_value: float = 0.0
    composition_recovery_value: float = 0.0
    under_recovery_risk: float = 0.0


@dataclass(frozen=True)
class InnovationDecision:
    action: InnovationAction
    selected: RankedInnovation | None
    ranked: tuple[RankedInnovation, ...]
    reason: str

    def as_dict(self) -> Mapping[str, object]:
        return {
            "schema": "glaciereq.akos.maximum-coherent-advance.v2",
            "orientation": "CEILING_FIRST",
            "action": self.action.value,
            "reason": self.reason,
            "selected_candidate": self.selected.candidate.candidate_id if self.selected else None,
            "ranked": [
                {
                    "candidate_id": item.candidate.candidate_id,
                    "technology": item.candidate.technology,
                    "score": item.score,
                    "coherent": item.coherent,
                    "blockers": list(item.blockers),
                    "recovery_value": item.recovery_value,
                    "composition_recovery_value": item.composition_recovery_value,
                    "under_recovery_risk": item.under_recovery_risk,
                }
                for item in self.ranked
            ],
        }


class MaximumCoherentAdvanceEngine:
    """Choose the strongest coherent advance from the ceiling, not the smallest floor move.

    Current implementation and proof measure the gap. They do not define the
    target ceiling. The engine treats detected capability contraction as an
    engineering input: recover displaced value, preserve unique lineage, compose
    compatible later gains, and prefer recovery-and-surpass when evidence supports
    a stronger coherent result than parity-only restoration.
    """

    def __init__(self, policy: InnovationPolicy | None = None) -> None:
        self.policy = policy or InnovationPolicy()
        self.policy.validate()

    def rank(self, candidate: FrontierCandidate) -> RankedInnovation:
        candidate.validate()
        blockers: list[str] = []
        p = self.policy
        if candidate.evidence_confidence < p.minimum_confidence:
            blockers.append("insufficient_evidence_confidence")
        if candidate.boundary_fit < p.minimum_boundary_fit:
            blockers.append("insufficient_boundary_fit")
        if candidate.regression_risk > p.maximum_regression_risk:
            blockers.append("regression_risk_above_limit")
        if (
            candidate.maturity in {FrontierMaturity.PREVIEW, FrontierMaturity.RESEARCH}
            and candidate.reversibility < p.minimum_reversibility_for_preview
        ):
            blockers.append("experimental_path_not_reversible_enough")
        blockers.extend(candidate.counterengineering.blockers())

        weighted_gain = sum(
            candidate.gain.as_dict()[name] * weight
            for name, weight in p.gain_weights.items()
        )
        recovery_value = candidate.counterengineering.recovery_value
        composition_recovery_value = candidate.counterengineering.composition_recovery_value
        under_recovery_risk = candidate.counterengineering.under_recovery_risk
        score = (
            weighted_gain
            * candidate.evidence_confidence
            * _MATURITY_FACTOR[candidate.maturity]
            + p.boundary_bonus * candidate.boundary_fit
            + p.novelty_bonus * candidate.novelty
            + p.ceiling_bonus * candidate.counterengineering.ceiling_alignment
            + p.recovery_bonus * recovery_value
            + p.recovery_composition_bonus * composition_recovery_value
            - p.under_recovery_penalty * under_recovery_risk
            - p.risk_penalty * candidate.regression_risk
            - p.cost_penalty * candidate.implementation_cost
        )
        if candidate.already_present:
            score -= 0.08
        return RankedInnovation(
            candidate=candidate,
            score=round(score, 6),
            coherent=not blockers,
            blockers=tuple(blockers),
            recovery_value=round(recovery_value, 6),
            composition_recovery_value=round(composition_recovery_value, 6),
            under_recovery_risk=round(under_recovery_risk, 6),
        )

    def decide(self, candidates: Iterable[FrontierCandidate]) -> InnovationDecision:
        ranked = tuple(
            sorted(
                (self.rank(candidate) for candidate in candidates),
                key=lambda item: (
                    -item.score,
                    -item.composition_recovery_value,
                    -item.recovery_value,
                    item.candidate.candidate_id,
                ),
            )
        )
        coherent = [item for item in ranked if item.coherent]
        if not coherent:
            return InnovationDecision(
                action=InnovationAction.HOLD,
                selected=None,
                ranked=ranked,
                reason="no evidence-backed coherent advance is currently executable",
            )

        selected = coherent[0]
        maturity = selected.candidate.maturity
        recovery = selected.candidate.counterengineering
        stable = maturity in {FrontierMaturity.STABLE, FrontierMaturity.SECURITY}

        if (
            recovery.contraction_detected
            and recovery.recovery_mode is RecoveryMode.RECOVER_AND_SURPASS
            and selected.score >= self.policy.experiment_threshold
        ):
            return InnovationDecision(
                InnovationAction.RECOVER_AND_SURPASS if stable else InnovationAction.EXPERIMENT,
                selected,
                ranked,
                (
                    "highest-scoring coherent advance restores displaced capability and surpasses the recovered ceiling"
                    if stable
                    else "recovery-and-surpass candidate requires measured reversible experiment"
                ),
            )
        if (
            recovery.contraction_detected
            and recovery.recovery_mode is RecoveryMode.RECOVER
            and selected.score >= self.policy.experiment_threshold
        ):
            return InnovationDecision(
                InnovationAction.RECOVER if stable else InnovationAction.EXPERIMENT,
                selected,
                ranked,
                (
                    "highest-scoring coherent advance restores displaced capability"
                    if stable
                    else "recovery candidate requires measured reversible experiment"
                ),
            )
        if selected.score >= self.policy.implementation_threshold and stable:
            return InnovationDecision(
                InnovationAction.IMPLEMENT,
                selected,
                ranked,
                "highest-scoring coherent stable advance",
            )
        if selected.score >= self.policy.experiment_threshold:
            return InnovationDecision(
                InnovationAction.EXPERIMENT,
                selected,
                ranked,
                "highest-scoring coherent advance requires measured experiment",
            )
        return InnovationDecision(
            InnovationAction.HOLD,
            selected,
            ranked,
            "frontier candidate is coherent but does not clear the advance threshold",
        )


def frontier_age_days(candidate: FrontierCandidate, *, now: datetime | None = None) -> float:
    candidate.validate()
    current = now or datetime.now(timezone.utc)
    published = datetime.fromisoformat(candidate.published_at.replace("Z", "+00:00"))
    if published.tzinfo is None:
        published = published.replace(tzinfo=timezone.utc)
    return max(0.0, (current - published.astimezone(timezone.utc)).total_seconds() / 86400.0)
