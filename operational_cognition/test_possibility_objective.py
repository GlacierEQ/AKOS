from operational_cognition.possibility_graph import PossibilityObjective


def test_possibility_objective_requires_positive_capability_power():
    objective = PossibilityObjective(capability_weights={"capability": 0.0})
    try:
        objective.validate()
    except ValueError as exc:
        assert "positive capability power" in str(exc)
    else:
        raise AssertionError("zero-power objectives must not generate ascent work")
