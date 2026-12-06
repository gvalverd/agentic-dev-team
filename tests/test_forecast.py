from agentic_team.forecast import percentile, simulate


def test_simulation_is_reproducible_and_ordered():
    a = simulate(20, [1, 2, 3], runs=500)
    b = simulate(20, [1, 2, 3], runs=500)
    assert a == b
    assert percentile(a, 0.5) <= percentile(a, 0.8) <= percentile(a, 0.95)


def test_constant_velocity_is_exact():
    days = simulate(10, [2.0], runs=50)
    assert set(days) == {5}
