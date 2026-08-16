from operational_cognition.ceiling import (
    CeilingEngine,
    CeilingObservation,
    CeilingPolicy,
    PowerDimension,
)


def test_ceiling_engine_targets_largest_high_leverage_gap():
    engine = CeilingEngine(CeilingPolicy(portfolio_width=2))
    plan = engine.plan(
        [
            CeilingObservation(
                PowerDimension.CAPABILITY,
                realized=0.45,
                available_ceiling=0.95,
                leverage=1.0,
                unlocks=("agent-federation", "cross-repo-composition"),
            ),
            CeilingObservation(
                PowerDimension.RESILIENCE,
                realized=0.70,
                available_ceiling=0.85,
                leverage=0.2,
            ),
        ]
    )
    assert plan.primary_target is not None
    assert plan.primary_target.dimension is PowerDimension.CAPABILITY
    assert plan.unrealized_power == 0.65


def test_constraints_generate_experiments_instead_of_terminal_hold():
    plan = CeilingEngine().plan(
        [
            CeilingObservation(
                PowerDimension.AUTONOMY,
                realized=0.30,
                available_ceiling=0.90,
                constraints=("low_confidence", "unknown_compatibility"),
            )
        ]
    )
    assert plan.primary_target is not None
    assert plan.primary_target.experiment_obligations == (
        "run an evidence-acquisition experiment",
        "build an adapter laboratory and compatibility matrix",
    )


def test_unknown_constraint_still_produces_actionable_experiment():
    plan = CeilingEngine().plan(
        [
            CeilingObservation(
                PowerDimension.EXECUTION,
                realized=0.50,
                available_ceiling=0.80,
                constraints=("provider-behavior-unknown",),
            )
        ]
    )
    assert plan.primary_target is not None
    assert plan.primary_target.experiment_obligations == (
        "design an isolated experiment that resolves constraint: provider-behavior-unknown",
    )


def test_no_gap_produces_no_fake_ascent_work():
    plan = CeilingEngine().plan(
        [
            CeilingObservation(
                PowerDimension.REACH,
                realized=0.80,
                available_ceiling=0.80,
            )
        ]
    )
    assert plan.targets == ()
    assert plan.unrealized_power == 0.0
