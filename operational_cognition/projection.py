from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import FrozenSet


class RepairClass(str, Enum):
    SOURCE_DEFECT = "source_defect"
    PROOF_DEFECT = "proof_defect"
    PROJECTION_DEFECT = "projection_defect"
    METADATA_DEFECT = "metadata_defect"
    AUTHORITY_DEFECT = "authority_defect"


@dataclass(frozen=True)
class CapabilityPlanes:
    """Keep apex_logic, implemented, evidenced, projected, and target state distinct."""

    apex_logic_claims: FrozenSet[str]
    implemented_claims: FrozenSet[str]
    verified_claims: FrozenSet[str]
    projected_claims: FrozenSet[str]
    target_claims: FrozenSet[str] = frozenset()

    def __post_init__(self) -> None:
        for field_name in (
            "apex_logic_claims",
            "implemented_claims",
            "verified_claims",
            "projected_claims",
            "target_claims",
        ):
            object.__setattr__(
                self,
                field_name,
                frozenset(getattr(self, field_name)),
            )

    def validate(self) -> None:
        if not self.implemented_claims.issubset(self.apex_logic_claims):
            raise ValueError("implemented claims must be represented in apex_logic state")
        if not self.verified_claims.issubset(self.implemented_claims):
            raise ValueError("verified claims must be a subset of implemented claims")
        if not self.projected_claims.issubset(self.verified_claims):
            raise ValueError("projected claims must be a subset of verified claims")

    def with_projection(self, claims: FrozenSet[str]) -> "CapabilityPlanes":
        candidate = CapabilityPlanes(
            apex_logic_claims=self.apex_logic_claims,
            implemented_claims=self.implemented_claims,
            verified_claims=self.verified_claims,
            projected_claims=claims,
            target_claims=self.target_claims,
        )
        candidate.validate()
        return candidate

    def with_verified(self, claims: FrozenSet[str]) -> "CapabilityPlanes":
        candidate = CapabilityPlanes(
            apex_logic_claims=self.apex_logic_claims,
            implemented_claims=self.implemented_claims,
            verified_claims=claims,
            projected_claims=self.projected_claims.intersection(claims),
            target_claims=self.target_claims,
        )
        candidate.validate()
        return candidate


@dataclass(frozen=True)
class RepairDirective:
    repair_class: RepairClass
    mutate_apex_logic_source: bool
    repair_plane: str


_REPAIR_DIRECTIVES = {
    RepairClass.SOURCE_DEFECT: RepairDirective(
        repair_class=RepairClass.SOURCE_DEFECT,
        mutate_apex_logic_source=True,
        repair_plane="apex_logic_or_implementation",
    ),
    RepairClass.PROOF_DEFECT: RepairDirective(
        repair_class=RepairClass.PROOF_DEFECT,
        mutate_apex_logic_source=False,
        repair_plane="evidence",
    ),
    RepairClass.PROJECTION_DEFECT: RepairDirective(
        repair_class=RepairClass.PROJECTION_DEFECT,
        mutate_apex_logic_source=False,
        repair_plane="projection",
    ),
    RepairClass.METADATA_DEFECT: RepairDirective(
        repair_class=RepairClass.METADATA_DEFECT,
        mutate_apex_logic_source=False,
        repair_plane="metadata",
    ),
    RepairClass.AUTHORITY_DEFECT: RepairDirective(
        repair_class=RepairClass.AUTHORITY_DEFECT,
        mutate_apex_logic_source=False,
        repair_plane="authority_ordering",
    ),
}


def classify_repair(repair_class: RepairClass) -> RepairDirective:
    try:
        return _REPAIR_DIRECTIVES[repair_class]
    except KeyError as exc:
        raise ValueError(f"unclassified repair class: {repair_class!r}") from exc


def assert_projection_non_interference(
    before: CapabilityPlanes,
    after: CapabilityPlanes,
    *,
    repair_class: RepairClass,
) -> None:
    """Fail if a repair launders projection constraints into protected source planes."""

    before.validate()
    after.validate()
    directive = classify_repair(repair_class)
    if after.target_claims != before.target_claims:
        raise ValueError("repair changed protected target claims")
    if directive.mutate_apex_logic_source:
        return
    if after.apex_logic_claims != before.apex_logic_claims:
        raise ValueError("non-source repair changed apex_logic claims")
    if after.implemented_claims != before.implemented_claims:
        raise ValueError("non-source repair changed implemented claims")
