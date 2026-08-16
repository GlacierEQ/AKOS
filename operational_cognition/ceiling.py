from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Iterable, Mapping


class PowerDimension(str, Enum):
    CAPABILITY = "capability"
    INTELLIGENCE = "intelligence"
    AUTONOMY = "autonomy"
    EXECUTION = "execution"
    REACH = "reach"
    LEVERAGE = "leverage"
    COMPOSABILITY = "composability"
    OPTIONALITY = "optionality"
    RESILIENCE = "resilience"
    LEARNING_RATE = "learning_rate"


@dataclass(frozen=True)
class CeilingObservation:
    dimension: PowerDimension
    realized: float
    available_ceiling: float
    confidence: float = 1.0
    leverage: float = 1.0
    unlocks: tuple[str, ...] = ()
    constraints: tuple[str, ...] = ()
    evidence_refs: tuple[str, ...] = ()

    def validate(self) -> None:
        for name in ("realized", "available_ceiling", "confidence", "leverage"):
            value = getattr(self, name)
            if not 0.0 <= value <= 1.0:
                raise ValueError(f"{name} must be between 0.0 and 1.0")
        if self.available_ceiling < self.realized:
            raise ValueError("available_ceiling cannot be below realized capability")
        if any(not item.strip() for item in self.unlocks):
            raise ValueError("unlocks cannot contain empty values")
        if any(not item.strip() for item in self.constraints):
            raise ValueError("constraints cannot contain empty values")
        if any(not item.strip() for item in self.evidence_refs):
            raise ValueError("evidence_refs cannot contain empty values")

    @property
    def gap(self) -> float:
        return round(self.available_ceiling - self.realized, 6)


@dataclass(frozen=True)
class AscentTarget:
    dimension: PowerDimension
    gap: float
    priority: float
    realized: float
    available_ceiling: float
    unlocks: tuple[str, ...]
    constraints: tuple[str, ...]
    experiment_obligations: tuple[str, ...]
    evidence_refs: tuple[str, ...]


@dataclass(frozen=True)
class CeilingPlan:
    targets: tuple[AscentTarget, ...]
    unrealized_power: float
    portfolio_power: float
    covered_dimensions: tuple[PowerDimension, ...]

    @property
    def primary_target(self) -> AscentTarget | None:
        return self.targets[0] if self.targets else None

    def as_dict(self) -> Mapping[str, object]:
        return {
            "schema": "glaciereq.akos.ceiling-plan.v1",
            "unrealized_power": self.unrealized_power,
            "portfolio_power": self.portfolio_power,
            "covered_dimensions": [item.value for item in self.covered_dimensions],
            "targets": [
                {
                    "dimension": item.dimension.value,
                    "gap": item.gap,
                    "priority": item.priority,
                    "realized": item.realized,
                    "available_ceiling": item.available_ceiling,
                    "unlocks": list(item.unlocks),
                    "constraints": list(item.constraints),
                    "experiment_obligations": list(item.experiment_obligations),
                    "evidence_refs": list(item.evidence_refs),
                }
                for item in self.targets
            ],
        }


@dataclass(frozen=True)
class CeilingPolicy:
    portfolio_width: int = 4
    unlock_bonus: float = 0.08
    leverage_weight: float = 0.35
    confidence_weight: float = 0.15
    minimum_gap: float = 0.01
    constraint_experiment_map: Mapping[str, str] = field(
        default_factory=lambda: {
            "low_confidence": "run an evidence-acquisition experiment",
            "high_regression_risk": "run shadow execution and differential regression measurement",
            "irreversible": "build a disposable replica or simulator before touching durable state",
            "unknown_compatibility": "build an adapter laboratory and compatibility matrix",
            "performance_unknown": "run representative load and latency races",
            "security_unknown": "run adversarial and fault-injection harnesses",
            "architecture_conflict": (
                "prototype competing compositions and preserve non-dominated behavior"
            ),
        }
    )

    def validate(self) -> None:
        if self.portfolio_width <= 0:
            raise ValueError("portfolio_width must be positive")
        if self.unlock_bonus < 0:
            raise ValueError("unlock_bonus must be non-negative")
        if not 0.0 <= self.leverage_weight <= 1.0:
            raise ValueError("leverage_weight must be between 0.0 and 1.0")
        if not 0.0 <= self.confidence_weight <= 1.0:
            raise ValueError("confidence_weight must be between 0.0 and 1.0")
        if not 0.0 <= self.minimum_gap <= 1.0:
            raise ValueError("minimum_gap must be between 0.0 and 1.0")
        if any(
            not key.strip() or not value.strip()
            for key, value in self.constraint_experiment_map.items()
        ):
            raise ValueError("constraint experiment mappings must not be empty")


class CeilingEngine:
    """Turn unrealized capability into an ordered ascent portfolio.

    This engine deliberately treats constraints as experiment generators instead
    of terminal gates. The objective is to attack the largest high-leverage gaps
    while preserving a portfolio wide enough to avoid one-path local optima.
    """

    def __init__(self, policy: CeilingPolicy | None = None) -> None:
        self.policy = policy or CeilingPolicy()
        self.policy.validate()

    def plan(self, observations: Iterable[CeilingObservation]) -> CeilingPlan:
        items = tuple(observations)
        for item in items:
            item.validate()

        targets = [self._target(item) for item in items if item.gap >= self.policy.minimum_gap]
        targets.sort(key=lambda item: (-item.priority, -item.gap, item.dimension.value))
        selected = tuple(targets[: self.policy.portfolio_width])

        unrealized_power = round(sum(item.gap for item in items), 6)
        portfolio_power = round(sum(item.priority for item in selected), 6)
        return CeilingPlan(
            targets=selected,
            unrealized_power=unrealized_power,
            portfolio_power=portfolio_power,
            covered_dimensions=tuple(item.dimension for item in selected),
        )

    def _target(self, item: CeilingObservation) -> AscentTarget:
        p = self.policy
        leverage_multiplier = 1.0 + p.leverage_weight * item.leverage
        confidence_multiplier = 1.0 - p.confidence_weight + p.confidence_weight * item.confidence
        unlock_multiplier = 1.0 + p.unlock_bonus * len(item.unlocks)
        priority = round(
            item.gap * leverage_multiplier * confidence_multiplier * unlock_multiplier,
            6,
        )
        obligations = tuple(self._obligation(constraint) for constraint in item.constraints)
        return AscentTarget(
            dimension=item.dimension,
            gap=item.gap,
            priority=priority,
            realized=item.realized,
            available_ceiling=item.available_ceiling,
            unlocks=item.unlocks,
            constraints=item.constraints,
            experiment_obligations=obligations,
            evidence_refs=item.evidence_refs,
        )

    def _obligation(self, constraint: str) -> str:
        mapped = self.policy.constraint_experiment_map.get(constraint)
        if mapped:
            return mapped
        return f"design an isolated experiment that resolves constraint: {constraint}"
