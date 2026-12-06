from agentic_team.backlog import Task
from agentic_team.router import next_tier, route

from .conftest import task


def T(**kw):
    return Task.model_validate(task(**kw))


def test_default_tier(config):
    assert route(T(), config).tier == "small"


def test_high_risk_bumps_one_level(config):
    d = route(T(risk="high"), config)
    assert d.tier == "medium"
    assert any("riesgo high" in r for r in d.reasons)


def test_ceiling_limits_routine_code(config):
    # riesgo alto + 8 puntos pediría frontier, pero el techo de código rutinario es medium
    assert route(T(risk="high", points=8), config).tier == "medium"


def test_sensitive_paths_force_frontier(config):
    d = route(T(role="developer", task="complex_code", touches=["src/auth/login.py"]), config)
    assert d.tier == "frontier"


def test_floor_for_security_review(config):
    assert route(T(role="reviewer_security", task="security_risk"), config).tier == "frontier"


def test_utilities_are_not_bumped(config):
    assert route(T(role="qa", task="run_tests", risk="high", points=13), config).tier == "none"


def test_escalation_overrides_ceiling(config):
    assert route(T(), config, escalated_to="frontier").tier == "frontier"


def test_escalation_ladder(config):
    assert next_tier(config, "small") == "medium"
    assert next_tier(config, "frontier") == "human"
    assert next_tier(config, "none") == "small"
