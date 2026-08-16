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
    graph = PossibilityGraph(nodes)
    graph.add_edge(
        PossibilityEdge(
            "reasoner",
            "mesh",
            PossibilityRelation.AMPLIFIES,
            synergy=0.8,
            unlocked_capabilities=frozenset({"agentic-execution"}),
        )
    )
    graph.add_edge(
        PossibilityEdge(
            "retriever",
            "reasoner",
            PossibilityRelation.SUPPLIES,
            synergy=0.55,
            unlocked_capabilities=frozenset({"grounded-reasoning"}),
        )
    )
    return graph


def test_graph_can_rank_compound_system_above_individual_nodes():
    objective = PossibilityObjective(
        capability_weights={"reasoning": 1.0, "execution": 1.0, "retrieval": 1.0},
        strength_weights={"intelligence": 0.4, "execution": 0.4},
    )
    candidates = graph().search_compositions(objective, max_size=3)
    assert candidates[0].node_ids == ("mesh", "reasoner", "retriever")
    assert "agentic-execution" in candidates[0].unlocked_capabilities
    assert "grounded-reasoning" in candidates[0].unlocked_capabilities


def test_graph_preserves_non_dominated_specialists_on_pareto_frontier():
    objective = PossibilityObjective(
        capability_weights={"reasoning": 1.0, "execution": 1.0, "retrieval": 1.0}
    )
    candidates = graph().search_compositions(objective, max_size=2, candidate_limit=10)
    frontier = graph().pareto_frontier(candidates)
    assert frontier
    assert any("reasoner" in item.node_ids for item in frontier)
    assert any(len(item.node_ids) == 2 for item in frontier)


def test_graph_requires_existing_endpoints_before_relation():
    g = PossibilityGraph(
        [CapabilityNode("one", CapabilityNodeKind.REPOSITORY, frozenset({"cap"}))]
    )
    try:
        g.add_edge(PossibilityEdge("one", "missing", PossibilityRelation.COMPOSES_WITH))
    except ValueError as exc:
        assert "endpoints" in str(exc)
    else:
        raise AssertionError("missing endpoint must be rejected")


def test_duplicate_structure_does_not_create_fake_power():
    g = PossibilityGraph(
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
    candidates = g.search_compositions(objective, max_size=2)
    assert len(candidates[0].node_ids) == 1
    frontier = g.pareto_frontier(candidates)
    assert all(len(item.node_ids) == 1 for item in frontier)
