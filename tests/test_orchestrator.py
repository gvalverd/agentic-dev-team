from pathlib import Path

from agentic_team.orchestrator import Orchestrator
from agentic_team.telemetry import Telemetry, read_events

from .conftest import task


def test_plan_mode_routes_everything_without_validating(config, make_backlog, tmp_path):
    bl = make_backlog([task(id="A"), task(id="B", depends_on=["A"], role="qa", task="run_tests")])
    tel = Telemetry(tmp_path / "r.jsonl")
    out = Orchestrator(config, bl, tmp_path, "plan", tel).run()
    assert [o.status for o in out] == ["planned", "planned"]
    assert [o.tier for o in out] == ["small", "none"]
    assert len(read_events(tmp_path / "r.jsonl")) == 2


def test_validate_mode_reports_failure_without_retrying(config, make_backlog, tmp_path):
    t = task(id="A", role="manager", task="docs_comms", output="estado.md")
    bl = make_backlog([t])
    Path(tmp_path / "estado.md").write_text("# Qué se ha hecho\n", encoding="utf-8")
    out = Orchestrator(config, bl, tmp_path, "validate", Telemetry(tmp_path / "r.jsonl")).run()
    assert out[0].status == "failed"
    assert out[0].attempts == 1
