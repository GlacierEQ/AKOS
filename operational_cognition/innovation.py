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
    HOLD = "hold"
    REJECT = "reject"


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


@dataclass(frozen=True)
class InnovationDecision:
    action: InnovationAction
    selected: RankedInnovation | None
    ranked: tuple[RankedInnovation, ...]
    reason: str

    def as_dict(self) -> Mapping[str, object]:
        return {
            "schema": "glaciereq.akos.maximum-coherent-advance.v1",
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
                }
                for item in self.ranked
            ],
        }


class MaximumCoherentAdvanceEngine:
    """Rank frontier changes by net capability gain without making smallness the objective.

    Risk, evidence and reversibility determine whether an advance is coherent.
    Once coherent, the engine selects the highest gain-dominant score.  Cost is
    intentionally a weak term: a more powerful implementation should not lose
    merely because a weaker implementation is cheaper or smaller.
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

        weighted_gain = sum(
            candidate.gain.as_dict()[name] * weight
            for name, weight in p.gain_weights.items()
        )
        score = (
            weighted_gain
            * candidate.evidence_confidence
            * _MATURITY_FACTOR[candidate.maturity]
            + p.boundary_bonus * candidate.boundary_fit
            + p.novelty_bonus * candidate.novelty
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
        )

    def decide(self, candidates: Iterable[FrontierCandidate]) -> InnovationDecision:
        ranked = tuple(
            sorted(
                (self.rank(candidate) for candidate in candidates),
                key=lambda item: (-item.score, item.candidate.candidate_id),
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
        if (
            selected.score >= self.policy.implementation_threshold
            and maturity in {FrontierMaturity.STABLE, FrontierMaturity.SECURITY}
        ):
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
