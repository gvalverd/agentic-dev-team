import json
import subprocess

from agentic_team.validators import ValidationContext, run_validator


def ctx(tmp_path, **values):
    return ValidationContext(tmp_path, values)


def test_markdown_sections(tmp_path):
    (tmp_path / "d.md").write_text("# Objetivo\n## Alcance\n", encoding="utf-8")
    spec = {"type": "markdown_sections", "path": "d.md", "sections": ["Objetivo", "Alcance"]}
    assert run_validator(spec, ctx(tmp_path)).status == "passed"
    spec["sections"].append("Riesgos")
    assert run_validator(spec, ctx(tmp_path)).status == "failed"


def test_metric_threshold_nested_keys(tmp_path):
    (tmp_path / "m.json").write_text(json.dumps({"best": {"auc": 0.84}}), encoding="utf-8")
    ok = {"type": "metric_threshold", "path": "m.json",
          "checks": [{"key": "best.auc", "op": ">=", "value": 0.8}]}
    assert run_validator(ok, ctx(tmp_path)).status == "passed"
    ok["checks"][0]["value"] = 0.9
    assert run_validator(ok, ctx(tmp_path)).status == "failed"


def test_regex_absent_finds_secret(tmp_path):
    (tmp_path / "a.py").write_text('API_KEY = "abcdefghijklmnopqrstuv"\n', encoding="utf-8")
    spec = {"type": "regex_absent", "root": ".",
            "patterns": ["(?i)api[_-]?key\\s*=\\s*['\"][A-Za-z0-9_\\-]{16,}"]}
    assert run_validator(spec, ctx(tmp_path)).status == "failed"


def test_placeholders_are_filled(tmp_path):
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "T9.md").write_text("x", encoding="utf-8")
    spec = {"type": "file_exists", "paths": ["out/{id}.md"]}
    assert run_validator(spec, ctx(tmp_path, id="T9")).status == "passed"


def test_human_approval_pending_and_passed(tmp_path):
    f = tmp_path / "approvals.yaml"
    f.write_text("items:\n  T1: {approved_by: pendiente}\n  T2: {approved_by: Gabriel, date: x}\n",
                 encoding="utf-8")
    c = ValidationContext(tmp_path, {"id": "T1"}, approvals_file=f)
    assert run_validator({"type": "human_approval", "item": "{id}"}, c).status == "pending"
    c.values["id"] = "T2"
    assert run_validator({"type": "human_approval", "item": "{id}"}, c).status == "passed"


def test_llm_judge_pending_without_model(tmp_path):
    (tmp_path / "d.md").write_text("# x\n", encoding="utf-8")
    spec = {"type": "llm_judge", "path": "d.md", "rubric": "rubrics/adr.yaml", "min_score": 4}
    from agentic_team.config import DEFAULT_CONFIG_DIR

    c = ValidationContext(tmp_path, {}, config_dir=DEFAULT_CONFIG_DIR)
    assert run_validator(spec, c).status == "pending"


def test_conventional_commits(tmp_path):
    def git(*a):
        subprocess.run(["git", *a], cwd=tmp_path, check=True, capture_output=True)
    git("init", "-q", "-b", "main")
    git("config", "user.email", "t@t")
    git("config", "user.name", "t")
    (tmp_path / "f").write_text("1")
    git("add", ".")
    git("commit", "-qm", "feat(api): añade endpoint")
    git("checkout", "-qb", "feat/x")
    (tmp_path / "f").write_text("2")
    git("commit", "-qam", "arreglos varios")
    spec = {"type": "conventional_commits", "range": "main..feat/x"}
    assert run_validator(spec, ctx(tmp_path)).status == "failed"


def test_unknown_validator_fails(tmp_path):
    assert run_validator({"type": "magia"}, ctx(tmp_path)).status == "failed"
