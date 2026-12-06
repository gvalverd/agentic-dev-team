"""Orquestador: recorre el backlog por oleadas, enruta, ejecuta, valida y escala.

    para cada oleada (tareas sin dependencias pendientes, en paralelo):
        para cada tarea:
            decisión = enrutar(tarea)
            resultado = ejecutar(tarea, decisión)
            validación = validar(resultado)
            si falla: reintentar en el mismo nivel o escalar al siguiente
            registrar todo en la telemetría

El paralelismo real lo dan las ramas de Git (una por tarea, cada una en su
worktree); este bucle decide el orden y deja la traza.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .backlog import Backlog, Task
from .config import Config
from .executors import ExecutionResult, execute
from .llm import LLMRouter
from .router import RouteDecision, next_tier, route
from .telemetry import Telemetry, Timer
from .validators import ValidationContext, ValidationResult, run_validator


@dataclass
class TaskOutcome:
    task_id: str
    tier: str
    status: str                      # passed | failed | pending | planned
    attempts: int
    validations: list[ValidationResult] = field(default_factory=list)
    decision: RouteDecision | None = None
    tokens: int = 0
    cost_eur: float | None = None


def overall(results: list[ValidationResult]) -> str:
    if any(r.status == "failed" for r in results):
        return "failed"
    if any(r.status == "pending" for r in results):
        return "pending"
    return "passed"


class Orchestrator:
    def __init__(self, config: Config, backlog: Backlog, root: Path, mode: str = "plan",
                 telemetry: Telemetry | None = None, approvals: Path | None = None):
        if mode not in {"plan", "validate", "live"}:
            raise ValueError("mode debe ser plan, validate o live")
        self.config, self.backlog, self.root, self.mode = config, backlog, root, mode
        self.llm = LLMRouter(config, dry_run=(mode != "live"))
        self.tel = telemetry or Telemetry(root / "runs" / "run.jsonl")
        self.approvals = approvals

    def context(self, task: Task) -> ValidationContext:
        values = {
            "id": task.id, "output": task.output or "", "project_dir": self.backlog.project_dir,
            "base": self.backlog.base_branch, "branch": task.branch,
            "template": task.template or "",
            "commit_range": task.commit_range or f"{self.backlog.base_branch}..{task.branch}",
        }
        return ValidationContext(self.root, values, self.llm, self.approvals, self.config.root)

    def validate(self, task: Task) -> list[ValidationResult]:
        spec = self.config.task_spec(task.role, task.task)
        ctx = self.context(task)
        return [run_validator(v, ctx) for v in spec.validators + task.extra_validators]

    def run_task(self, task: Task, wave: int) -> TaskOutcome:
        retries = int(self.config.routing["retries"]["per_tier"])
        max_esc = int(self.config.routing["retries"]["max_escalations"])
        escalated_to: str | None = None
        attempts, escalations, tokens, cost = 0, 0, 0, None
        while True:
            decision = route(task, self.config, escalated_to)
            base = {"task": {"id": task.id, "story": task.story, "role": task.role,
                             "type": decision.role_task, "branch": task.branch, "wave": wave},
                    "route": {"tier": decision.tier, "executor": decision.executor,
                              "reasons": decision.reasons}}
            for _ in range(retries + 1):
                attempts += 1
                with Timer() as t:
                    try:
                        ex = execute(task, decision, self.backlog, self.config, self.root,
                                     self.mode, self.llm)
                    except Exception as exc:  # p. ej. ningún proveedor de modelo disponible
                        ex = ExecutionResult("failed", f"{type(exc).__name__}: {exc}")
                tokens += ex.input_tokens + ex.output_tokens
                if ex.cost_eur is not None:
                    cost = (cost or 0.0) + ex.cost_eur
                self.tel.emit("execute", **base, attempt=attempts, duration_ms=t.ms,
                              execution={"status": ex.status, "detail": ex.detail,
                                         "provider": ex.provider, "model": ex.model},
                              tokens={"input": ex.input_tokens, "output": ex.output_tokens},
                              cost={"eur": ex.cost_eur})
                if self.mode == "plan":
                    return TaskOutcome(task.id, decision.tier, "planned", attempts,
                                       decision=decision, tokens=tokens, cost_eur=cost)
                with Timer() as t:
                    results = self.validate(task)
                status = overall(results)
                self.tel.emit("validate", **base, attempt=attempts, duration_ms=t.ms,
                              outcome=status,
                              validations=[{"type": r.validator, "status": r.status,
                                            "detail": r.detail} for r in results])
                if status != "failed" or self.mode == "validate":
                    return TaskOutcome(task.id, decision.tier, status, attempts, results,
                                       decision, tokens, cost)
            # agotados los reintentos en este nivel: escalar
            escalations += 1
            nxt = next_tier(self.config, decision.tier)
            self.tel.emit("escalate", **base, to_tier=nxt, escalations=escalations)
            if nxt == "human" or escalations > max_esc:
                return TaskOutcome(task.id, "human", "pending", attempts, results,
                                   decision, tokens, cost)
            escalated_to = nxt

    def run(self, only: set[str] | None = None) -> list[TaskOutcome]:
        outcomes = []
        for i, wave in enumerate(self.backlog.waves(), start=1):
            for task in wave:
                if only and task.id not in only:
                    continue
                outcomes.append(self.run_task(task, i))
        return outcomes
