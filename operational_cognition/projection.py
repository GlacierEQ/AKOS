from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class ChangeClass(str, Enum):
    SOURCE_DEFECT = "source_defect"
    IMPLEMENTATION_UPGRADE = "implementation_upgrade"
    ARCHITECTURE_UPGRADE = "architecture_upgrade"
    PROOF_DEFECT = "proof_defect"
    PROJECTION_DEFECT = "projection_defect"
    METADATA_DEFECT = "metadata_defect"
    SELECTION_DEFECT = "selection_defect"
    TARGET_ADVANCE = "target_advance"


# Compatibility name for callers that still speak in repair terms.
RepairClass = ChangeClass


@dataclass(frozen=True)
class CapabilityPlanes:
    """Keep rich APEX, implementation, evidence, projection, and target state distinct."""

    apex_logic_claims: frozenset[str]
    implemented_claims: frozenset[str]
    verified_claims: frozenset[str]
    projected_claims: frozenset[str]
    target_claims: frozenset[str] = frozenset()
    selected_claims: frozenset[str] = frozenset()
    challenger_claims: frozenset[str] = frozenset()
    capability_donor_claims: frozenset[str] = frozenset()

    def __post_init__(self) -> None:
        for field_name in (
            "apex_logic_claims",
            "implemented_claims",
            "verified_claims",
            "projected_claims",
            "target_claims",
            "selected_claims",
            "challenger_claims",
            "capability_donor_claims",
        ):
            object.__setattr__(self, field_name, frozenset(getattr(self, field_name)))

    def validate(self) -> None:
        if not self.implemented_claims.issubset(self.apex_logic_claims):
            raise ValueError("implemented claims must be represented in APEX capability state")
        if not self.verified_claims.issubset(self.implemented_claims):
            raise ValueError("verified claims must be a subset of implemented claims")
        if not self.projected_claims.issubset(self.verified_claims):
            raise ValueError("projected claims must be a subset of verified claims")
        if not self.selected_claims.issubset(self.apex_logic_claims | self.target_claims):
            raise ValueError("selected claims must come from APEX capability or target state")
        if not self.challenger_claims.issubset(self.apex_logic_claims | self.target_claims):
            raise ValueError("challenger claims must come from APEX capability or target state")
        if not self.capability_donor_claims.issubset(self.apex_logic_claims):
            raise ValueError("capability donor claims must be represented in APEX capability state")

    def with_projection(self, claims: frozenset[str]) -> CapabilityPlanes:
        return self._replace(projected_claims=claims)

    def with_verified(self, claims: frozenset[str]) -> CapabilityPlanes:
        return self._replace(
            verified_claims=claims,
            projected_claims=self.projected_claims.intersection(claims),
        )

    def with_selection(
        self,
        selected: frozenset[str],
        *,
        challengers: frozenset[str] | None = None,
        donors: frozenset[str] | None = None,
    ) -> CapabilityPlanes:
        return self._replace(
            selected_claims=selected,
            challenger_claims=self.challenger_claims if challengers is None else challengers,
            capability_donor_claims=self.capability_donor_claims if donors is None else donors,
        )

    def with_implementation(
        self,
        *,
        apex_logic_claims: frozenset[str],
        implemented_claims: frozenset[str],
        verified_claims: frozenset[str] | None = None,
        target_claims: frozenset[str] | None = None,
    ) -> CapabilityPlanes:
        verified = self.verified_claims if verified_claims is None else verified_claims
        return self._replace(
            apex_logic_claims=apex_logic_claims,
            implemented_claims=implemented_claims,
            verified_claims=verified,
            projected_claims=self.projected_claims.intersection(verified),
            target_claims=self.target_claims if target_claims is None else target_claims,
        )

    def _replace(self, **changes: frozenset[str]) -> CapabilityPlanes:
        values = {
            "apex_logic_claims": self.apex_logic_claims,
            "implemented_claims": self.implemented_claims,
            "verified_claims": self.verified_claims,
            "projected_claims": self.projected_claims,
            "target_claims": self.target_claims,
            "selected_claims": self.selected_claims,
            "challenger_claims": self.challenger_claims,
            "capability_donor_claims": self.capability_donor_claims,
        }
        values.update(changes)
        candidate = CapabilityPlanes(**values)
        candidate.validate()
        return candidate


@dataclass(frozen=True)
class ChangeDirective:
    change_class: ChangeClass
    mutate_apex_logic_source: bool
    mutate_implementation: bool
    mutate_target: bool
    preferred_plane: str
    requires_verification: bool = True

    @property
    def repair_class(self) -> ChangeClass:
        return self.change_class

    @property
    def repair_plane(self) -> str:
        return self.preferred_plane


RepairDirective = ChangeDirective


_CHANGE_DIRECTIVES = {
    ChangeClass.SOURCE_DEFECT: ChangeDirective(
        ChangeClass.SOURCE_DEFECT, True, True, False, "apex_logic_or_implementation"
    ),
    ChangeClass.IMPLEMENTATION_UPGRADE: ChangeDirective(
        ChangeClass.IMPLEMENTATION_UPGRADE, True, True, False, "implementation"
    ),
    ChangeClass.ARCHITECTURE_UPGRADE: ChangeDirective(
        ChangeClass.ARCHITECTURE_UPGRADE, True, True, True, "architecture"
    ),
    ChangeClass.PROOF_DEFECT: ChangeDirective(
        ChangeClass.PROOF_DEFECT, False, True, False, "evidence"
    ),
    ChangeClass.PROJECTION_DEFECT: ChangeDirective(
        ChangeClass.PROJECTION_DEFECT, False, False, False, "projection"
    ),
    ChangeClass.METADATA_DEFECT: ChangeDirective(
        ChangeClass.METADATA_DEFECT, False, False, False, "metadata"
    ),
    ChangeClass.SELECTION_DEFECT: ChangeDirective(
        ChangeClass.SELECTION_DEFECT, False, False, False, "selection"
    ),
    ChangeClass.TARGET_ADVANCE: ChangeDirective(
        ChangeClass.TARGET_ADVANCE, True, True, True, "implementation_and_target"
    ),
}


def classify_change(change_class: ChangeClass) -> ChangeDirective:
    try:
        return _CHANGE_DIRECTIVES[change_class]
    except KeyError as exc:
        raise ValueError(f"unclassified APEX change class: {change_class!r}") from exc


def classify_repair(repair_class: RepairClass) -> RepairDirective:
    return classify_change(repair_class)


def assert_apex_evolution(
    before: CapabilityPlanes,
    after: CapabilityPlanes,
    *,
    change_class: ChangeClass,
) -> None:
    """Protect evidence and lineage while allowing verified capability growth."""

    before.validate()
    after.validate()
    directive = classify_change(change_class)

    if not directive.mutate_target and after.target_claims != before.target_claims:
        raise ValueError(
            "change altered protected target claims without an APEX target/architecture class"
        )

    if (
        not directive.mutate_apex_logic_source
        and after.apex_logic_claims != before.apex_logic_claims
    ):
        raise ValueError("change altered APEX capability state without a source/upgrade class")

    if (
        not directive.mutate_implementation
        and after.implemented_claims != before.implemented_claims
    ):
        raise ValueError("change altered implementation outside an implementation-capable class")

    # Projection and metadata fixes may narrow claims, but never erase richer capability.
    if change_class in {ChangeClass.PROJECTION_DEFECT, ChangeClass.METADATA_DEFECT}:
        if after.implemented_claims != before.implemented_claims:
            raise ValueError("projection/metadata change altered implementation")
        if after.apex_logic_claims != before.apex_logic_claims:
            raise ValueError("projection/metadata change altered APEX capability state")

    # Proof work may improve observability/implementation but cannot delete existing capability.
    if change_class is ChangeClass.PROOF_DEFECT:
        if not before.apex_logic_claims.issubset(after.apex_logic_claims):
            raise ValueError("proof change deleted APEX capability")
        if not before.implemented_claims.issubset(after.implemented_claims):
            raise ValueError("proof change deleted implemented capability")

    # Current selection is always revisable; changing it must not destroy challengers or donors.
    if change_class is ChangeClass.SELECTION_DEFECT:
        if not before.capability_donor_claims.issubset(after.capability_donor_claims):
            raise ValueError("selection change discarded capability donors")

    # Material upgrades may replace implementation, but verified checkpoints remain represented
    # in APEX capability or target state so lineage can preserve what was previously proven.
    if change_class in {
        ChangeClass.SOURCE_DEFECT,
        ChangeClass.IMPLEMENTATION_UPGRADE,
        ChangeClass.ARCHITECTURE_UPGRADE,
        ChangeClass.TARGET_ADVANCE,
    }:
        preserved = after.apex_logic_claims | after.target_claims
        if not before.verified_claims.issubset(preserved):
            raise ValueError(
                "upgrade erased a previously verified capability from APEX and target state"
            )
        if not before.capability_donor_claims.issubset(
            after.capability_donor_claims | after.apex_logic_claims
        ):
            raise ValueError("upgrade erased capability-donor lineage")


def assert_projection_non_interference(
    before: CapabilityPlanes,
    after: CapabilityPlanes,
    *,
    repair_class: RepairClass,
) -> None:
    """Compatibility wrapper over the APEX evolution invariant."""

    assert_apex_evolution(before, after, change_class=repair_class)
