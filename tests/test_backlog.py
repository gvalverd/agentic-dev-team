import pytest
from pydantic import ValidationError

from .conftest import STORY, task


def test_waves_respect_dependencies(make_backlog):
    bl = make_backlog([task(id="A"), task(id="B", depends_on=["A"]), task(id="C"),
                       task(id="D", depends_on=["B", "C"])])
    assert [[t.id for t in w] for w in bl.waves()] == [["A", "C"], ["B"], ["D"]]


def test_cycle_is_rejected(make_backlog):
    with pytest.raises(ValidationError, match="circulares"):
        make_backlog([task(id="A", depends_on=["B"]), task(id="B", depends_on=["A"])])


def test_unknown_dependency_is_rejected(make_backlog):
    with pytest.raises(ValidationError, match="no existe"):
        make_backlog([task(id="A", depends_on=["Z"])])


def test_acceptance_must_be_gherkin(make_backlog):
    from agentic_team.backlog import Story

    bad = dict(STORY, acceptance=["Que funcione"])
    with pytest.raises(ValidationError, match="Dado/Cuando/Entonces"):
        Story.model_validate(bad)


def test_acceptance_accepts_gender_and_number_variants():
    from agentic_team.backlog import Story

    ok = dict(STORY, acceptance=["Dada la narrativa, cuando se revisa, entonces cubre todo",
                                 "Dados los supuestos, cuando se aplica, entonces ahorra"])
    assert Story.model_validate(ok)
