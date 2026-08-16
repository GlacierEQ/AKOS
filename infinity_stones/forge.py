"""Search Infinity Stone compositions for objective power instead of mere validity."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from itertools import combinations
from math import isfinite
from numbers import Real
from re import findall

from .composition import compose_loadout
from .models import ManifestError, StoneManifest, UpgradeManifest
from .registry import StoneRegistry


_STATUS_EVIDENCE = {
    "VERIFIED": 3,
    "CANDIDATE_EXTENSION": 2,
    "CANDIDATE": 1,
}


def _normalize_signal(value: str) -> str:
    return " ".join(findall(r"[a-z0-9]+", value.casefold()))


@dataclass(frozen=True)
class ForgeObjective:
    """Weighted capability signals the Forge should maximize."""

    signal_weights: Mapping[str, float]
    max_stones: int = 4
    max_upgrades: int = 2
    node_limit: int = 16
    upgrade_limit: int = 8
    candidate_limit: int = 24

    def validate(self) -> None:
        if not self.signal_weights:
            raise ValueError("forge objective requires capability signals")
        normalized: set[str] = set()
        positive = 0.0
        for signal, weight in self.signal_weights.items():
            if not isinstance(signal, str) or not signal.strip():
                raise ValueError("forge objective signals must be non-empty strings")
            if isinstance(weight, bool) or not isinstance(weight, Real):
                raise ValueError("forge objective weights must be finite numbers")
            numeric_weight = float(weight)
            if not isfinite(numeric_weight):
                raise ValueError("forge objective weights must be finite numbers")
            if numeric_weight < 0:
                raise ValueError("forge objective weights must be non-negative")
            key = _normalize_signal(signal)
            if key in normalized:
                raise ValueError("forge objective contains duplicate normalized signals")
            normalized.add(key)
            positive += numeric_weight
        if positive <= 0:
            raise ValueError("forge objective requires positive capability power")
        for name in ("max_stones", "node_limit", "upgrade_limit", "candidate_limit"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                raise ValueError(f"{name} must be a positive integer")
        if (
            isinstance(self.max_upgrades, bool)
            or not isinstance(self.max_upgrades, int)
            or self.max_upgrades < 0
        ):
            raise ValueError("max_upgrades must be a non-negative integer")


@dataclass(frozen=True)
class InterfaceLink:
    """Exact normalized output-to-input bridge declared by two selected stones."""

    producer: str
    consumer: str
    output: str
    input: str


@dataclass(frozen=True)
class ForgedLoadout:
    stones: tuple[str, ...]
    upgrades: tuple[str, ...]
    digest: str
    matched_signals: tuple[str, ...]
    weighted_power: float
    objective_coverage: float
    composition_lift: float
    upgrade_lift: float
    interface_links: tuple[InterfaceLink, ...]
    evidence_floor: int
    status_profile: tuple[tuple[str, str], ...]
    source_paths: tuple[str, ...]

    @property
    def component_count(self) -> int:
        return len(self.stones) + len(self.upgrades)

    @property
    def experiment_required(self) -> bool:
        return self.evidence_floor < _STATUS_EVIDENCE["VERIFIED"]

    def as_dict(self) -> Mapping[str, object]:
        return {
            "stones": list(self.stones),
            "upgrades": list(self.upgrades),
            "digest": self.digest,
            "matched_signals": list(self.matched_signals),
            "weighted_power": self.weighted_power,
            "objective_coverage": self.objective_coverage,
            "composition_lift": self.composition_lift,
            "upgrade_lift": self.upgrade_lift,
            "interface_links": [
                {
                    "producer": item.producer,
                    "consumer": item.consumer,
                    "output": item.output,
                    "input": item.input,
                }
                for item in self.interface_links
            ],
            "evidence_floor": self.evidence_floor,
            "status_profile": [list(item) for item in self.status_profile],
            "source_paths": list(self.source_paths),
            "experiment_required": self.experiment_required,
        }


@dataclass(frozen=True)
class ForgeResult:
    """Ranked bounded search with explicit authority over optimum claims."""

    ranked: tuple[ForgedLoadout, ...]
    frontier: tuple[ForgedLoadout, ...]
    unresolved_signals: tuple[str, ...]
    deferred_signals: tuple[str, ...]
    search_truncated: bool
    invalid_loadouts_skipped: int

    @property
    def complete_search(self) -> bool:
        return not self.search_truncated

    @property
    def primary(self) -> ForgedLoadout | None:
        """Return a global best only when the bounded registry search was complete."""

        return self.ranked[0] if self.complete_search and self.ranked else None

    @property
    def best_known(self) -> ForgedLoadout | None:
        """Return the strongest candidate observed, without claiming global optimality."""

        return self.ranked[0] if self.ranked else None

    def as_dict(self) -> Mapping[str, object]:
        return {
            "schema": "glaciereq.akos.infinity-capability-forge.v1",
            "complete_search": self.complete_search,
            "ranked": [item.as_dict() for item in self.ranked],
            "frontier": [item.as_dict() for item in self.frontier],
            "unresolved_signals": list(self.unresolved_signals),
            "deferred_signals": list(self.deferred_signals),
            "search_truncated": self.search_truncated,
            "invalid_loadouts_skipped": self.invalid_loadouts_skipped,
        }


class CapabilityForge:
    """Find powerful Stone loadouts without making structure itself the score.

    Objective power comes only from unique requested capability signals exposed
    by selected stones or valid upgrades. More stones, laws, manifests, or
    components receive no automatic credit. When the search is intentionally
    bounded, candidates remain useful but cannot masquerade as a global optimum.
    """

    def __init__(self, registry: StoneRegistry) -> None:
        self.registry = registry

    def search(self, objective: ForgeObjective) -> ForgeResult:
        objective.validate()
        objective_map = {
            _normalize_signal(signal): (signal, float(weight))
            for signal, weight in objective.signal_weights.items()
        }
        objective_total = sum(weight for _signal, weight in objective_map.values())

        selected_stones = self._select_stones(objective_map, objective.node_limit)
        selected_upgrades, upgrades_truncated = self._select_upgrades(
            objective_map,
            objective.upgrade_limit,
        )
        stones_truncated = len(self.registry.stones) > len(selected_stones)
        search_truncated = stones_truncated or upgrades_truncated

        candidates: list[ForgedLoadout] = []
        invalid = 0
        max_stones = min(objective.max_stones, len(selected_stones))
        max_upgrades = min(objective.max_upgrades, len(selected_upgrades))

        upgrade_sets: list[tuple[UpgradeManifest, ...]] = [()]
        for upgrade_count in range(1, max_upgrades + 1):
            upgrade_sets.extend(combinations(selected_upgrades, upgrade_count))

        for stone_count in range(1, max_stones + 1):
            for stones in combinations(selected_stones, stone_count):
                for upgrades in upgrade_sets:
                    try:
                        candidate = self._candidate(
                            stones,
                            upgrades,
                            objective_map,
                            objective_total,
                        )
                    except ManifestError:
                        invalid += 1
                        continue
                    if candidate.weighted_power > 0.0:
                        candidates.append(candidate)

        candidates.sort(key=self._sort_key)
        ranked = tuple(candidates[: objective.candidate_limit])
        frontier = self._pareto(candidates)
        matched_any = {
            _normalize_signal(signal)
            for candidate in candidates
            for signal in candidate.matched_signals
        }
        registry_signals = self._registry_capability_signals()
        deferred = tuple(
            original
            for normalized, (original, _weight) in objective_map.items()
            if normalized not in matched_any
            and search_truncated
            and normalized in registry_signals
        )
        deferred_normalized = {_normalize_signal(item) for item in deferred}
        unresolved = tuple(
            original
            for normalized, (original, _weight) in objective_map.items()
            if normalized not in matched_any and normalized not in deferred_normalized
        )
        return ForgeResult(
            ranked=ranked,
            frontier=frontier,
            unresolved_signals=unresolved,
            deferred_signals=deferred,
            search_truncated=search_truncated,
            invalid_loadouts_skipped=invalid,
        )

    def _select_stones(
        self,
        objective_map: Mapping[str, tuple[str, float]],
        node_limit: int,
    ) -> tuple[StoneManifest, ...]:
        stones = tuple(self.registry.stones.values())
        if len(stones) <= node_limit:
            return tuple(sorted(stones, key=lambda item: item.id))

        potentials = []
        for stone in stones:
            direct = self._matched_power(stone.capability_signals, objective_map)
            relational = 0.0
            for other in stones:
                if other.id == stone.id:
                    continue
                if self._interface_links((stone, other)):
                    relational = max(
                        relational,
                        self._matched_power(other.capability_signals, objective_map),
                    )
            potentials.append((direct + relational, direct, stone.id, stone))
        potentials.sort(key=lambda item: (-item[0], -item[1], item[2]))
        return tuple(item[3] for item in potentials[:node_limit])

    def _select_upgrades(
        self,
        objective_map: Mapping[str, tuple[str, float]],
        upgrade_limit: int,
    ) -> tuple[tuple[UpgradeManifest, ...], bool]:
        relevant = [
            (
                self._matched_power(upgrade.capability_signals, objective_map),
                upgrade.id,
                upgrade,
            )
            for upgrade in self.registry.upgrades.values()
            if self._matched_power(upgrade.capability_signals, objective_map) > 0.0
        ]
        relevant.sort(key=lambda item: (-item[0], item[1]))
        truncated = len(relevant) > upgrade_limit
        return tuple(item[2] for item in relevant[:upgrade_limit]), truncated

    def _candidate(
        self,
        stones: tuple[StoneManifest, ...],
        upgrades: tuple[UpgradeManifest, ...],
        objective_map: Mapping[str, tuple[str, float]],
        objective_total: float,
    ) -> ForgedLoadout:
        plan = compose_loadout(
            self.registry,
            stones=[item.id for item in stones],
            upgrades=[item.id for item in upgrades],
        )
        stone_signals = tuple(
            dict.fromkeys(
                signal
                for stone in stones
                for signal in stone.capability_signals
            )
        )
        upgrade_signals = tuple(
            dict.fromkeys(
                signal
                for upgrade in upgrades
                for signal in upgrade.capability_signals
            )
        )
        all_signals = (*stone_signals, *upgrade_signals)
        matched = self._matched_originals(all_signals, objective_map)
        power = round(
            sum(objective_map[_normalize_signal(signal)][1] for signal in matched),
            6,
        )
        coverage = round(power / objective_total, 6)

        stone_power = self._matched_power(stone_signals, objective_map)
        strongest_single = max(
            (
                self._matched_power(stone.capability_signals, objective_map)
                for stone in stones
            ),
            default=0.0,
        )
        composition_lift = round(max(0.0, stone_power - strongest_single), 6)
        stone_normalized = {_normalize_signal(signal) for signal in stone_signals}
        upgrade_only = tuple(
            signal
            for signal in upgrade_signals
            if _normalize_signal(signal) not in stone_normalized
        )
        upgrade_lift = round(self._matched_power(upgrade_only, objective_map), 6)

        statuses = tuple(
            sorted(
                (
                    *((stone.id, stone.status) for stone in stones),
                    *((upgrade.id, upgrade.status) for upgrade in upgrades),
                )
            )
        )
        evidence_floor = min(
            (_STATUS_EVIDENCE.get(status, 0) for _identity, status in statuses),
            default=0,
        )
        source_paths = tuple(
            sorted(
                {
                    *(stone.source_path for stone in stones),
                    *(upgrade.source_path for upgrade in upgrades),
                }
            )
        )
        return ForgedLoadout(
            stones=plan.stones,
            upgrades=plan.upgrades,
            digest=plan.digest,
            matched_signals=matched,
            weighted_power=power,
            objective_coverage=coverage,
            composition_lift=composition_lift,
            upgrade_lift=upgrade_lift,
            interface_links=self._interface_links(stones),
            evidence_floor=evidence_floor,
            status_profile=statuses,
            source_paths=source_paths,
        )

    def _registry_capability_signals(self) -> frozenset[str]:
        signals = [
            signal
            for stone in self.registry.stones.values()
            for signal in stone.capability_signals
        ]
        signals.extend(
            signal
            for upgrade in self.registry.upgrades.values()
            for signal in upgrade.capability_signals
        )
        return frozenset(_normalize_signal(signal) for signal in signals)

    @staticmethod
    def _matched_originals(
        signals: Iterable[str],
        objective_map: Mapping[str, tuple[str, float]],
    ) -> tuple[str, ...]:
        available = {_normalize_signal(signal) for signal in signals}
        return tuple(
            original
            for normalized, (original, _weight) in objective_map.items()
            if normalized in available
        )

    @classmethod
    def _matched_power(
        cls,
        signals: Iterable[str],
        objective_map: Mapping[str, tuple[str, float]],
    ) -> float:
        matched = cls._matched_originals(signals, objective_map)
        return sum(objective_map[_normalize_signal(signal)][1] for signal in matched)

    @staticmethod
    def _interface_links(stones: tuple[StoneManifest, ...]) -> tuple[InterfaceLink, ...]:
        links: list[InterfaceLink] = []
        for producer in stones:
            for consumer in stones:
                if producer.id == consumer.id:
                    continue
                consumer_inputs = {
                    _normalize_signal(value): value for value in consumer.inputs
                }
                for output in producer.outputs:
                    normalized = _normalize_signal(output)
                    if normalized in consumer_inputs:
                        links.append(
                            InterfaceLink(
                                producer=producer.id,
                                consumer=consumer.id,
                                output=output,
                                input=consumer_inputs[normalized],
                            )
                        )
        links.sort(
            key=lambda item: (
                item.producer,
                item.consumer,
                _normalize_signal(item.output),
            )
        )
        return tuple(links)

    @classmethod
    def _pareto(cls, candidates: list[ForgedLoadout]) -> tuple[ForgedLoadout, ...]:
        frontier = [
            candidate
            for candidate in candidates
            if not any(
                cls._dominates(other, candidate)
                for other in candidates
                if other is not candidate
            )
        ]
        frontier.sort(key=cls._sort_key)
        return tuple(frontier)

    @staticmethod
    def _dominates(other: ForgedLoadout, candidate: ForgedLoadout) -> bool:
        other_signals = {_normalize_signal(item) for item in other.matched_signals}
        candidate_signals = {
            _normalize_signal(item) for item in candidate.matched_signals
        }
        other_links = {
            (item.producer, item.consumer, _normalize_signal(item.output))
            for item in other.interface_links
        }
        candidate_links = {
            (item.producer, item.consumer, _normalize_signal(item.output))
            for item in candidate.interface_links
        }
        no_worse = (
            other_signals.issuperset(candidate_signals)
            and other.upgrade_lift >= candidate.upgrade_lift
            and other.evidence_floor >= candidate.evidence_floor
            and other_links.issuperset(candidate_links)
        )
        if not no_worse:
            return False
        strictly_better = (
            other_signals > candidate_signals
            or other.upgrade_lift > candidate.upgrade_lift
            or other.evidence_floor > candidate.evidence_floor
            or other_links > candidate_links
        )
        same_power_redundant_superset = (
            other_signals == candidate_signals
            and other.upgrade_lift == candidate.upgrade_lift
            and other.evidence_floor == candidate.evidence_floor
            and other_links == candidate_links
            and set(other.stones).issubset(candidate.stones)
            and set(other.upgrades).issubset(candidate.upgrades)
            and other.component_count < candidate.component_count
        )
        return strictly_better or same_power_redundant_superset

    @staticmethod
    def _sort_key(
        item: ForgedLoadout,
    ) -> tuple[float, float, float, int, int, tuple[str, ...], tuple[str, ...]]:
        return (
            -item.weighted_power,
            -item.composition_lift,
            -item.upgrade_lift,
            -item.evidence_floor,
            item.component_count,
            item.stones,
            item.upgrades,
        )
