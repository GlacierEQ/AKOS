from operational_cognition.ascent import ApexAscentEngine
from operational_cognition.ceiling import CeilingObservation, PowerDimension
from operational_cognition.possibility_graph import (
    CapabilityNode,
    CapabilityNodeKind,
    PossibilityEdge,
    PossibilityGraph,
    PossibilityObjective,
    PossibilityRelation,
)


def estate_graph() -> PossibilityGraph:
    graph = PossibilityGraph(
        [
            CapabilityNode(
                "reasoner",
                CapabilityNodeKind.MODEL,
                frozenset({"reasoning"}),
                strengths={"intelligence": 0.95},
            ),
            CapabilityNode(
                "retriever",
                CapabilityNodeKind.MECHANISM,
                frozenset({"retrieval"}),
                strengths={"intelligence": 0.75},
            ),
            CapabilityNode(
                "echo-mesh",
                CapabilityNodeKind.RUNTIME,
                frozenset({"execution", "federation"}),
                strengths={"execution": 0.95},
            ),
        ]
    )
    graph.add_edge(
        PossibilityEdge(
            "retriever",
            "reasoner",
            PossibilityRelation.SUPPLIES,
            synergy=0.6,
            unlocked_capabilities=frozenset({"grounded-reasoning"}),
        )
    )
    graph.add_edge(
        PossibilityEdge(
            "reasoner",
            "echo-mesh",
            PossibilityRelation.AMPLIFIES,
            synergy=0.8,
            unlocked_capabilities=frozenset({"agentic-execution"}),
        )
    )
    return graph


def test_ascent_engine_moves_multiple_ceiling_dimensions_at_once():
    observations = [
        CeilingObservation(
            PowerDimension.INTELLIGENCE,
            realized=0.35,
            available_ceiling=0.95,
            unlocks=("deeper-planning",),
        ),
        CeilingObservation(
            PowerDimension.EXECUTION,
            realized=0.40,
            available_ceiling=0.90,
            unlocks=("autonomous-delivery",),
        ),
    ]
    objectives = {
        PowerDimension.INTELLIGENCE: PossibilityObjective(
            capability_weights={"reasoning": 1.0, "retrieval": 1.0},
            strength_weights={"intelligence": 0.5},
        ),
        PowerDimension.EXECUTION: PossibilityObjective(
            capability_weights={"execution": 1.0, "reasoning": 0.7},
            strength_weights={"execution": 0.5},
        ),
    }
    portfolio = ApexAscentEngine().plan(
        observations,
        estate_graph(),
        objectives,
    )
    assert set(portfolio.dimensions_in_motion) == {
        PowerDimension.INTELLIGENCE,
        PowerDimension.EXECUTION,
    }
    assert portfolio.experiments


def test_duplicate_dimension_observations_do_not_duplicate_dispatch():
    objective = PossibilityObjective(
        capability_weights={"reasoning": 1.0, "retrieval": 1.0}
    )
    portfolio = ApexAscentEngine().plan(
        [
            CeilingObservation(
                PowerDimension.INTELLIGENCE,
                realized=0.30,
                available_ceiling=0.80,
            ),
            CeilingObservation(
                PowerDimension.INTELLIGENCE,
                realized=0.40,
                available_ceiling=0.95,
            ),
        ],
        estate_graph(),
        {PowerDimension.INTELLIGENCE: objective},
    )
    assert portfolio.ceiling.covered_dimensions == (PowerDimension.INTELLIGENCE,)
    signatures = {
        (item.target, item.composition.node_ids)
        for item in portfolio.experiments
    }
    assert len(signatures) == len(portfolio.experiments)


def test_ascent_engine_preserves_prior_power_and_measures_emergence():
    portfolio = ApexAscentEngine().plan(
        [
            CeilingObservation(
                PowerDimension.INTELLIGENCE,
                realized=0.30,
                available_ceiling=0.95,
                constraints=("architecture_conflict",),
            )
        ],
        estate_graph(),
        {
            PowerDimension.INTELLIGENCE: PossibilityObjective(
                capability_weights={"reasoning": 1.0, "retrieval": 1.0},
            )
        },
    )
    experiment = portfolio.experiments[0]
    assert "preserve every non-dominated prior capability during the experiment" in (
        experiment.obligations
    )
    assert "measure emergent gain against each component in isolation" in (
        experiment.obligations
    )
    assert any("competing compositions" in item for item in experiment.obligations)


def test_missing_possibility_objective_creates_search_work_not_paralysis():
    portfolio = ApexAscentEngine().plan(
        [
            CeilingObservation(
                PowerDimension.AUTONOMY,
                realized=0.20,
                available_ceiling=0.90,
            )
        ],
        estate_graph(),
        {},
    )
    assert portfolio.active is True
    assert portfolio.experiments == ()
    assert portfolio.unresolved_targets[0].dimension is PowerDimension.AUTONOMY
    assert "search the estate and frontier" in (
        portfolio.unresolved_targets[0].next_action
    )


def test_off_target_estate_does_not_emit_fake_ascent_experiment():
    graph = PossibilityGraph(
        [
            CapabilityNode(
                "unrelated",
                CapabilityNodeKind.REPOSITORY,
                frozenset({"unrelated-capability"}),
            )
        ]
    )
    portfolio = ApexAscentEngine().plan(
        [
            CeilingObservation(
                PowerDimension.AUTONOMY,
                realized=0.20,
                available_ceiling=0.90,
            )
        ],
        graph,
        {
            PowerDimension.AUTONOMY: PossibilityObjective(
                capability_weights={"autonomous-execution": 1.0}
            )
        },
    )
    assert portfolio.experiments == ()
    assert portfolio.unresolved_targets[0].reason == (
        "no_estate_candidate_covers_target"
    )
