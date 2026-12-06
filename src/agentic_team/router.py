"""Enrutador: decide qué nivel de modelo hace cada tarea y deja escrito por qué.

Principio: empezar por el nivel más barato que pueda hacer bien la tarea y
subir solo cuando haya una señal (riesgo, tamaño, ficheros sensibles) o
cuando la validación falle. Cada decisión lleva sus motivos para auditarla.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .backlog import Task
from .config import Config


@dataclass
class RouteDecision:
    task_id: str
    role_task: str
    tier: str
    executor: str
    reasons: list[str] = field(default_factory=list)


def _bump(config: Config, tier: str, steps: int) -> str:
    """Sube `steps` peldaños dentro de los niveles de LLM (small < medium < frontier)."""
    llm_tiers = ["small", "medium", "frontier"]
    if tier not in llm_tiers or steps <= 0:
        return tier
    idx = min(llm_tiers.index(tier) + steps, len(llm_tiers) - 1)
    return llm_tiers[idx]


def _max_tier(config: Config, a: str, b: str) -> str:
    return a if config.tier_order(a) >= config.tier_order(b) else b


def route(task: Task, config: Config, escalated_to: str | None = None) -> RouteDecision:
    spec = config.task_spec(task.role, task.task)
    rules = config.routing
    tier = spec.tier
    reasons = [f"nivel por defecto de {spec.ref}: {tier}"]

    bump = 0
    risk_bump = int(rules["signals"]["risk"].get(task.risk, 0))
    if risk_bump:
        bump += risk_bump
        reasons.append(f"riesgo {task.risk}: +{risk_bump}")
    for rule in rules["signals"].get("story_points", []):
        if task.points >= rule["gte"]:
            bump += int(rule["bump"])
            reasons.append(f"{task.points} puntos (>= {rule['gte']}): {rule['bump']:+d}")
    new_tier = _bump(config, tier, bump)
    if new_tier != tier:
        reasons.append(f"sube de {tier} a {new_tier}")
        tier = new_tier

    sens = rules["signals"].get("sensitive_paths", {})
    hits = [p for p in sens.get("patterns", []) for t in task.touches if p in t.lower()]
    if hits and config.tier_order(tier) >= config.tier_order("small"):
        floor = sens["min_tier"]
        if config.tier_order(floor) > config.tier_order(tier):
            reasons.append(f"toca rutas sensibles {sorted(set(hits))}: mínimo {floor}")
            tier = floor

    floor = rules.get("floors", {}).get(spec.ref)
    if floor and config.tier_order(floor) > config.tier_order(tier):
        reasons.append(f"suelo fijado para {spec.ref}: {floor}")
        tier = floor
    ceiling = rules.get("ceilings", {}).get(spec.ref)
    if ceiling and config.tier_order(tier) > config.tier_order(ceiling) and not escalated_to:
        reasons.append(f"techo fijado para {spec.ref}: {ceiling}")
        tier = ceiling

    if escalated_to:
        tier = _max_tier(config, tier, escalated_to)
        reasons.append(f"escalado tras fallo de validación: {escalated_to}")

    executor = spec.executor.replace("{template}", task.template or "")
    return RouteDecision(task.id, spec.ref, tier, executor, reasons)


def next_tier(config: Config, tier: str) -> str:
    """Siguiente peldaño de la escalera para tareas que usan modelos."""
    ladder = ["small", "medium", "frontier", "human"]
    if tier not in ladder:
        # una utilidad o plantilla que falla no se arregla con un modelo más grande
        # de forma automática: la revisa un modelo pequeño y, si no, una persona
        return "small" if tier in {"none", "template", "classic_ml"} else "human"
    return ladder[min(ladder.index(tier) + 1, len(ladder) - 1)]
