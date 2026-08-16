from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from infinity_stones.forge import CapabilityForge, ForgeObjective
from infinity_stones.projections import canonical_stone_payload
from infinity_stones.registry import StoneRegistry


ROOT = Path(__file__).resolve().parents[1]


def registry() -> StoneRegistry:
    return StoneRegistry.load(ROOT)


def test_manifest_runtime_preserves_power_bearing_interfaces() -> None:
    manifest = registry().stone("web design pro")

    assert (
        "multidimensional information architecture for recruiter, technical, "
        "executive, learning, and machine surfaces"
    ) in manifest.owns
    assert "canonical resume master" in manifest.inputs
    assert "multidimensional-experience-graph" in manifest.outputs
    assert "experience-graph-compiler" in manifest.tools
    assert "experience-graph-compiler" in manifest.capability_signals

    payload = canonical_stone_payload(manifest)
    assert payload["purpose"]["owns"] == list(manifest.owns)
    assert payload["interfaces"]["inputs"] == list(manifest.inputs)
    assert payload["interfaces"]["tools"] == list(manifest.tools)


def test_complementary_stones_beat_either_singleton_without_structure_bonus() -> None:
    result = CapabilityForge(registry()).search(
        ForgeObjective(
            signal_weights={
                "mission-to-subgraph-resolution": 1.0,
                "multidimensional-experience-architecture": 1.0,
            },
            max_upgrades=0,
        )
    )

    assert result.primary is not None
    assert result.primary.stones == ("stone-monolith", "stone-web-design-pro")
    assert result.primary.weighted_power == 2.0
    assert result.primary.objective_coverage == 1.0
    assert result.primary.composition_lift == 1.0
    assert result.primary.experiment_required is True


def test_redundant_stones_do_not_manufacture_power() -> None:
    result = CapabilityForge(registry()).search(
        ForgeObjective(
            signal_weights={"resume-fact-graph-reconciliation": 1.0},
            max_upgrades=0,
        )
    )

    assert result.primary is not None
    assert result.primary.stones == ("stone-resume-master",)
    assert result.primary.upgrades == ()
    assert result.primary.weighted_power == 1.0
    assert result.primary.composition_lift == 0.0
    assert result.primary.component_count == 1


def test_upgrade_power_is_attributed_to_upgrade_not_composition_lift() -> None:
    result = CapabilityForge(registry()).search(
        ForgeObjective(
            signal_weights={
                "resume-fact-graph-reconciliation": 1.0,
                (
                    "identify the highest-value recruiter, ATS, technical, or "
                    "web-design improvement"
                ): 1.0,
            },
            max_stones=1,
            max_upgrades=1,
        )
    )

    assert result.primary is not None
    assert result.primary.stones == ("stone-resume-master",)
    assert result.primary.upgrades == ("upgrade-resume-do-it-again",)
    assert result.primary.weighted_power == 2.0
    assert result.primary.composition_lift == 0.0
    assert result.primary.upgrade_lift == 1.0


def test_declared_output_input_wiring_is_discovered_without_becoming_score() -> None:
    result = CapabilityForge(registry()).search(
        ForgeObjective(
            signal_weights={
                "resume-fact-graph-reconciliation": 1.0,
                "multidimensional-experience-architecture": 1.0,
            },
            max_upgrades=0,
        )
    )

    assert result.primary is not None
    links = result.primary.interface_links
    assert any(
        link.producer == "stone-resume-master"
        and link.consumer == "stone-web-design-pro"
        and link.output == "canonical-resume-master"
        and link.input == "canonical resume master"
        for link in links
    )


def test_pareto_frontier_preserves_evidence_and_ceiling_tradeoff() -> None:
    result = CapabilityForge(registry()).search(
        ForgeObjective(
            signal_weights={
                "resume-fact-graph-reconciliation": 1.0,
                "mission-to-subgraph-resolution": 1.0,
            },
            max_upgrades=0,
        )
    )

    signatures = {(item.stones, item.evidence_floor) for item in result.frontier}
    assert (("stone-resume-master",), 3) in signatures
    assert (("stone-monolith", "stone-resume-master"), 1) in signatures


def test_unknown_objective_power_is_reported_not_fabricated() -> None:
    result = CapabilityForge(registry()).search(
        ForgeObjective(
            signal_weights={"quantum-gravity-repository-teleportation": 1.0},
            max_upgrades=0,
        )
    )

    assert result.primary is None
    assert result.ranked == ()
    assert result.frontier == ()
    assert result.unresolved_signals == (
        "quantum-gravity-repository-teleportation",
    )


def test_invalid_compositions_are_skipped_not_promoted() -> None:
    base = registry()
    psysoc = base.stones["stone-psysoc-x"]
    stones = dict(base.stones)
    stones[psysoc.id] = replace(
        psysoc,
        incompatible_stones=("stone-resume-master",),
    )
    modified = StoneRegistry(
        root=base.root,
        stones=stones,
        upgrades=base.upgrades,
        aliases=base.aliases,
    )

    result = CapabilityForge(modified).search(
        ForgeObjective(
            signal_weights={
                "audience-motive-modeling": 1.0,
                "resume-fact-graph-reconciliation": 1.0,
            },
            max_upgrades=0,
        )
    )

    assert result.invalid_loadouts_skipped > 0
    assert all(
        not {
            "stone-psysoc-x",
            "stone-resume-master",
        }.issubset(candidate.stones)
        for candidate in result.ranked
    )


def test_upgrade_search_is_bounded_by_relevance_and_reports_truncation() -> None:
    resume_signal = (
        "identify the highest-value recruiter, ATS, technical, or "
        "web-design improvement"
    )
    generic_signal = (
        "identify the single highest-value improvement after a successful pass"
    )
    result = CapabilityForge(registry()).search(
        ForgeObjective(
            signal_weights={resume_signal: 2.0, generic_signal: 1.0},
            max_stones=1,
            max_upgrades=1,
            upgrade_limit=1,
        )
    )

    assert result.search_truncated is True
    assert resume_signal not in result.unresolved_signals
    assert generic_signal in result.unresolved_signals
    assert all(
        candidate.upgrades in {(), ("upgrade-resume-do-it-again",)}
        for candidate in result.ranked
    )


def test_zero_power_and_duplicate_normalized_objectives_are_rejected() -> None:
    for objective, message in (
        (
            ForgeObjective(signal_weights={"capability": 0.0}),
            "positive capability power",
        ),
        (
            ForgeObjective(
                signal_weights={
                    "resume-fact-graph-reconciliation": 1.0,
                    "resume fact graph reconciliation": 1.0,
                }
            ),
            "duplicate normalized signals",
        ),
    ):
        try:
            objective.validate()
        except ValueError as exc:
            assert message in str(exc)
        else:
            raise AssertionError("invalid forge objective must be rejected")
