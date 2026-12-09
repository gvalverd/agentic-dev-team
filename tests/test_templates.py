from agentic_team.executors.core import REPO, find_template, render_template

CTX = {"project": "demo", "package": "demo"}


def _template(base, name="mini"):
    src = base / "templates" / name
    (src / "src" / "{{ package }}").mkdir(parents=True)
    (src / "pyproject.toml.j2").write_text('name = "{{ project }}"\n', encoding="utf-8")
    (src / "src" / "{{ package }}" / "__init__.py.j2").write_text("", encoding="utf-8")
    (src / "README.md").write_text("copia literal\n", encoding="utf-8")
    return src


def test_project_template_wins_over_framework(tmp_path):
    _template(tmp_path, "ml_tabular")
    assert find_template("ml_tabular", tmp_path) == tmp_path / "templates" / "ml_tabular"


def test_framework_template_when_project_has_none(tmp_path):
    assert find_template("ml_tabular", tmp_path) == REPO / "templates" / "ml_tabular"
    assert find_template("no_existe", tmp_path) is None


def test_missing_template_fails(tmp_path):
    res = render_template("no_existe", tmp_path / "project", CTX, tmp_path)
    assert res.status == "failed"


def test_applies_next_to_unrelated_content(tmp_path):
    _template(tmp_path)
    dest = tmp_path / "project"
    (dest / "data" / "raw").mkdir(parents=True)
    (dest / "data" / "raw" / "train.csv").write_text("x\n", encoding="utf-8")
    res = render_template("mini", dest, CTX, tmp_path)
    assert res.status == "done"
    assert (dest / "pyproject.toml").read_text(encoding="utf-8") == 'name = "demo"\n'
    assert (dest / "src" / "demo" / "__init__.py").exists()
    assert (dest / "README.md").read_text(encoding="utf-8") == "copia literal\n"
    assert (dest / "data" / "raw" / "train.csv").read_text(encoding="utf-8") == "x\n"


def test_clash_writes_nothing(tmp_path):
    _template(tmp_path)
    dest = tmp_path / "project"
    dest.mkdir()
    (dest / "pyproject.toml").write_text("mío\n", encoding="utf-8")
    res = render_template("mini", dest, CTX, tmp_path)
    assert res.status == "skipped"
    assert "pyproject.toml" in res.detail
    assert (dest / "pyproject.toml").read_text(encoding="utf-8") == "mío\n"
    assert not (dest / "src").exists()
    assert not (dest / "README.md").exists()


def test_reapplying_is_skipped(tmp_path):
    _template(tmp_path)
    dest = tmp_path / "project"
    assert render_template("mini", dest, CTX, tmp_path).status == "done"
    assert render_template("mini", dest, CTX, tmp_path).status == "skipped"
