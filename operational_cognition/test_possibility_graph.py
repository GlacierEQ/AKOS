from operational_cognition.possibility_graph import (
    CapabilityNode,
    CapabilityNodeKind,
    PossibilityEdge,
    PossibilityGraph,
    PossibilityObjective,
    PossibilityRelation,
)


def graph() -> PossibilityGraph:
    nodes = [
        CapabilityNode(
            "reasoner",
            CapabilityNodeKind.MODEL,
            frozenset({"reasoning"}),
            strengths={"intelligence": 0.95},
            source_ref="GlacierEQ/reasoner@a1",
        ),
        CapabilityNode(
            "mesh",
            CapabilityNodeKind.RUNTIME,
            frozenset({"execution", "federation"}),
            strengths={"execution": 0.90},
            source_ref="GlacierEQ/ECHO@b2",
        ),
        CapabilityNode(
            "retriever",
            CapabilityNodeKind.MECHANISM,
            frozenset({"retrieval"}),
            strengths={"intelligence": 0.70},
            source_ref="GlacierEQ/retriever@c3",
        ),
    ]
    result = PossibilityGraph(nodes)
    result.add_edge(
        PossibilityEdge(
            "reasoner",
            "mesh",
            PossibilityRelation.AMPLIFIES,
            synergy=0.8,
            unlocked_capabilities=frozenset({"agentic-execution"}),
        )
    )
    result.add_edge(
        PossibilityEdge(
            "retriever",
            "reasoner",
            PossibilityRelation.SUPPLIES,
            synergy=0.55,
            unlocked_capabilities=frozenset({"grounded-reasoning"}),
        )
    )
    return result


def test_graph_can_rank_compound_system_above_individual_nodes():
    objective = PossibilityObjective(
        capability_weights={
            "reasoning": 1.0,
            "execution": 1.0,
            "retrieval": 1.0,
        },
        strength_weights={"intelligence": 0.4, "execution": 0.4},
    )
    candidates = graph().search_compositions(objective, max_size=3)
    assert candidates[0].node_ids == ("mesh", "reasoner", "retriever")
    assert "agentic-execution" in candidates[0].unlocked_capabilities
    assert "grounded-reasoning" in candidates[0].unlocked_capabilities


def test_unlocked_target_capability_counts_as_objective_coverage():
    result = graph()
    objective = PossibilityObjective(
        capability_weights={"agentic-execution": 1.0}
    )
    candidates = result.search_compositions(objective, max_size=2)
    composition = next(
        item
        for item in candidates
        if item.node_ids == ("mesh", "reasoner")
    )
    assert composition.objective_coverage == 1.0
    assert composition.objective_capabilities == ("agentic-execution",)
    assert "agentic-execution" in composition.capability_union


def test_relational_potential_preserves_low_standalone_synergy_node():
    result = PossibilityGraph(
        [
            CapabilityNode(
                "anchor",
                CapabilityNodeKind.MODEL,
                frozenset({"base"}),
            ),
            CapabilityNode(
                "decoy",
                CapabilityNodeKind.MODEL,
                frozenset({"decoy"}),
            ),
            CapabilityNode(
                "latent",
                CapabilityNodeKind.MECHANISM,
                frozenset({"latent-mechanism"}),
            ),
        ]
    )
    result.add_edge(
        PossibilityEdge(
            "anchor",
            "latent",
            PossibilityRelation.UNLOCKS,
            synergy=1.0,
            unlocked_capabilities=frozenset({"target"}),
        )
    )
    objective = PossibilityObjective(
        capability_weights={"base": 1.0, "decoy": 0.9, "target": 2.0}
    )
    candidates = result.search_compositions(
        objective,
        max_size=2,
        node_limit=2,
    )
    assert any(
        item.node_ids == ("anchor", "latent")
        and item.objective_coverage == round(3.0 / 3.9, 6)
        for item in candidates
    )


def test_search_returns_entire_bounded_space_before_pareto_selection():
    result = PossibilityGraph(
        [
            CapabilityNode("a", CapabilityNodeKind.MODEL, frozenset({"a"})),
            CapabilityNode("b", CapabilityNodeKind.MODEL, frozenset({"b"})),
            CapabilityNode("c", CapabilityNodeKind.MODEL, frozenset({"c"})),
        ]
    )
    objective = PossibilityObjective(
        capability_weights={"a": 3.0, "b": 2.0, "c": 1.0}
    )
    candidates = result.search_compositions(
        objective,
        max_size=2,
        node_limit=3,
    )
    assert len(candidates) == 6
    assert any(item.node_ids == ("c",) for item in candidates)


def test_pareto_frontier_preserves_distinct_tradeoff_specialists():
    result = PossibilityGraph(
        [
            CapabilityNode(
                "reasoner",
                CapabilityNodeKind.MODEL,
                frozenset({"reasoning"}),
            ),
            CapabilityNode(
                "executor",
                CapabilityNodeKind.RUNTIME,
                frozenset({"execution"}),
            ),
        ]
    )
    result.add_edge(
        PossibilityEdge(
            "reasoner",
            "executor",
            PossibilityRelation.COMPOSES_WITH,
            synergy=-0.4,
        )
    )
    objective = PossibilityObjective(
        capability_weights={"reasoning": 1.0, "execution": 1.0}
    )
    candidates = result.search_compositions(objective, max_size=2)
    frontier = result.pareto_frontier(candidates)
    assert {item.node_ids for item in frontier} == {
        ("executor",),
        ("reasoner",),
        ("executor", "reasoner"),
    }


def test_graph_requires_existing_endpoints_before_relation():
    result = PossibilityGraph(
        [CapabilityNode("one", CapabilityNodeKind.REPOSITORY, frozenset({"cap"}))]
    )
    try:
        result.add_edge(
            PossibilityEdge(
                "one",
                "missing",
                PossibilityRelation.COMPOSES_WITH,
            )
        )
    except ValueError as exc:
        assert "endpoints" in str(exc)
    else:
        raise AssertionError("missing endpoint must be rejected")


def test_duplicate_structure_does_not_create_fake_power():
    result = PossibilityGraph(
        [
            CapabilityNode(
                "reasoner-a",
                CapabilityNodeKind.MODEL,
                frozenset({"reasoning"}),
                strengths={"intelligence": 0.9},
            ),
            CapabilityNode(
                "reasoner-b",
                CapabilityNodeKind.MODEL,
                frozenset({"reasoning"}),
                strengths={"intelligence": 0.9},
            ),
        ]
    )
    objective = PossibilityObjective(
        capability_weights={"reasoning": 1.0},
        strength_weights={"intelligence": 0.5},
    )
    candidates = result.search_compositions(objective, max_size=2)
    assert len(candidates[0].node_ids) == 1
    frontier = result.pareto_frontier(candidates)
    assert all(len(item.node_ids) == 1 for item in frontier)
