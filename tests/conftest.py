import pytest

from agentic_team.backlog import Backlog
from agentic_team.config import load_config

STORY = {
    "id": "HU-01", "title": "t", "as_a": "analista", "i_want": "x", "so_that": "y", "points": 3,
    "acceptance": ["Dado algo, cuando pasa, entonces ocurre"],
}


def task(**kw):
    base = {"id": "T1", "story": "HU-01", "role": "developer", "task": "routine_code",
            "title": "t", "branch": "feat/t1"}
    base.update(kw)
    return base


@pytest.fixture
def config():
    return load_config()


@pytest.fixture
def make_backlog():
    def _make(tasks):
        return Backlog.model_validate({"project": "demo", "project_dir": "demo",
                                       "stories": [STORY], "tasks": tasks})
    return _make
