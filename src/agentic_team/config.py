"""Carga de la configuración: niveles de modelo, roles y reglas de enrutado."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

DEFAULT_CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"


@dataclass
class TaskSpec:
    """Definición de una tarea dentro de un rol (config/roles.yaml)."""

    role: str
    key: str
    name: str
    tier: str
    executor: str
    validators: list[dict[str, Any]] = field(default_factory=list)

    @property
    def ref(self) -> str:
        return f"{self.role}.{self.key}"


@dataclass
class Config:
    models: dict[str, Any]
    roles: dict[str, Any]
    routing: dict[str, Any]
    root: Path

    @property
    def ladder(self) -> list[str]:
        return list(self.models["escalation_ladder"])

    def tier_order(self, tier: str) -> int:
        return int(self.models["tiers"][tier]["order"])

    def task_spec(self, role: str, key: str) -> TaskSpec:
        try:
            raw = self.roles["roles"][role]["tasks"][key]
        except KeyError as exc:
            raise KeyError(f"No existe la tarea {role}.{key} en roles.yaml") from exc
        return TaskSpec(
            role=role,
            key=key,
            name=raw["name"],
            tier=raw["tier"],
            executor=raw["executor"],
            validators=list(raw.get("validators", [])),
        )

    def catalog(self) -> list[TaskSpec]:
        out = []
        for role, rdata in self.roles["roles"].items():
            for key in rdata["tasks"]:
                out.append(self.task_spec(role, key))
        return out


def load_config(config_dir: str | Path | None = None) -> Config:
    root = Path(config_dir) if config_dir else DEFAULT_CONFIG_DIR

    def read(name: str) -> dict[str, Any]:
        with open(root / name, encoding="utf-8") as fh:
            return yaml.safe_load(fh)

    return Config(
        models=read("models.yaml"),
        roles=read("roles.yaml"),
        routing=read("routing.yaml"),
        root=root,
    )
