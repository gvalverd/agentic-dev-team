"""Backlog: historias y tareas, con validación de esquema y orden de ejecución.

El backlog es la "memoria de trabajo" compartida. En un equipo real vive en Jira;
aquí se guarda en YAML y los trackers (trackers/) lo sincronizan con Jira o GitHub.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml
from pydantic import BaseModel, Field, field_validator, model_validator


class Story(BaseModel):
    id: str
    title: str
    as_a: str
    i_want: str
    so_that: str
    points: int = Field(ge=1, le=13)
    acceptance: list[str] = Field(min_length=1)

    @field_validator("acceptance")
    @classmethod
    def gherkin(cls, items: list[str]) -> list[str]:
        for it in items:
            low = it.lower()
            # "Dado", "Dada", "Dados" o "Dadas", según el sustantivo que sigue
            if not (re.search(r"\bdad[oa]s?\b", low) and "cuando" in low and "entonces" in low):
                raise ValueError(f"Criterio sin formato Dado/Cuando/Entonces: {it!r}")
        return items


class Task(BaseModel):
    id: str
    story: str
    role: str
    task: str
    title: str
    branch: str
    depends_on: list[str] = Field(default_factory=list)
    risk: str = "low"
    points: int = 1
    output: str | None = None
    template: str | None = None
    template_dest: str = ""         # subcarpeta del proyecto donde se aplica la plantilla
    run: str | None = None          # comando determinista para util/plantilla/ML clásico
    touches: list[str] = Field(default_factory=list)
    commit_range: str | None = None  # para validar commits: "all" o "a..b"
    extra_validators: list[dict] = Field(default_factory=list)

    @field_validator("risk")
    @classmethod
    def risk_level(cls, v: str) -> str:
        if v not in {"low", "medium", "high"}:
            raise ValueError("risk debe ser low, medium o high")
        return v


class Backlog(BaseModel):
    project: str
    project_dir: str
    base_branch: str = "main"
    stories: list[Story]
    tasks: list[Task]

    @model_validator(mode="after")
    def consistency(self) -> Backlog:
        story_ids = {s.id for s in self.stories}
        task_ids = [t.id for t in self.tasks]
        if len(task_ids) != len(set(task_ids)):
            raise ValueError("Hay identificadores de tarea repetidos")
        known = set(task_ids)
        for t in self.tasks:
            if t.story not in story_ids:
                raise ValueError(f"{t.id}: la historia {t.story} no existe")
            for dep in t.depends_on:
                if dep not in known:
                    raise ValueError(f"{t.id}: depende de {dep}, que no existe")
        self.waves()  # lanza error si hay ciclos
        return self

    def by_id(self) -> dict[str, Task]:
        return {t.id: t for t in self.tasks}

    def waves(self) -> list[list[Task]]:
        """Ordena las tareas en oleadas: todas las de una oleada pueden ir en paralelo.

        Es una ordenación topológica por niveles (algoritmo de Kahn).
        """
        pending = {t.id: set(t.depends_on) for t in self.tasks}
        tasks = self.by_id()
        done: set[str] = set()
        waves: list[list[Task]] = []
        while pending:
            ready = sorted(tid for tid, deps in pending.items() if deps <= done)
            if not ready:
                raise ValueError(f"Dependencias circulares entre: {sorted(pending)}")
            waves.append([tasks[tid] for tid in ready])
            for tid in ready:
                pending.pop(tid)
            done.update(ready)
        return waves


def load_backlog(path: str | Path) -> Backlog:
    with open(path, encoding="utf-8") as fh:
        return Backlog.model_validate(yaml.safe_load(fh))
