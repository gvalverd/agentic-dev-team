from __future__ import annotations

import shlex
import shutil
import subprocess  # noqa: S404
import sys
from dataclasses import dataclass
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined

from ..backlog import Backlog, Task
from ..config import Config
from ..llm import LLMRouter
from ..router import RouteDecision

REPO = Path(__file__).resolve().parents[3]
ROLE_PROMPTS = REPO / "adapters" / "claude-code" / ".claude" / "agents"


@dataclass
class ExecutionResult:
    status: str            # done | planned | skipped | failed | pending
    detail: str = ""
    provider: str | None = None
    model: str | None = None
    input_tokens: int = 0
    output_tokens: int = 0
    cost_eur: float | None = None


def role_prompt(role: str) -> str:
    f = ROLE_PROMPTS / f"{role.replace('_', '-')}.md"
    return f.read_text(encoding="utf-8") if f.exists() else f"Actúas como {role}."


def task_prompt(task: Task, backlog: Backlog) -> str:
    story = next(s for s in backlog.stories if s.id == task.story)
    crit = "\n".join(f"- {c}" for c in story.acceptance)
    return (
        f"Proyecto: {backlog.project} (carpeta {backlog.project_dir})\n"
        f"Historia {story.id}: como {story.as_a}, quiero {story.i_want}, para {story.so_that}.\n"
        f"Criterios de aceptación:\n{crit}\n\n"
        f"Tarea {task.id}: {task.title}\n"
        f"Entregable: {task.output or 'cambios en el código'}\n"
        "Trabaja solo en lo que pide la tarea y deja los tests en verde."
    )


def _run(cmd: str, root: Path) -> ExecutionResult:
    args = shlex.split(cmd)
    if args and args[0] == "python":
        args[0] = sys.executable
    proc = subprocess.run(args, cwd=root, capture_output=True, text=True, timeout=1800)  # noqa: S603
    tail = " | ".join((proc.stdout + proc.stderr).strip().splitlines()[-2:])
    return ExecutionResult("done" if proc.returncode == 0 else "failed", tail)


def find_template(name: str, root: Path) -> Path | None:
    """Carpeta de la plantilla: primero la del proyecto (root/templates), después la del
    framework. Un proyecto que usa agentic-dev-team como dependencia no copia templates/."""
    for base in (root / "templates", REPO / "templates"):
        if (base / name).is_dir():
            return base / name
    return None


def render_template(name: str, dest: Path, context: dict[str, str], root: Path) -> ExecutionResult:
    """Aplica la plantilla en dest. No sobrescribe nada: si algún fichero que generaría ya
    existe, no escribe ninguno. El resto del contenido de dest (p. ej. data/raw con los
    datos descargados) no impide aplicarla."""
    src = find_template(name, root)
    if src is None:
        return ExecutionResult("failed", f"no existe la plantilla {name} ni en {root} ni en "
                                         f"el framework")
    env = Environment(loader=FileSystemLoader(str(src)), undefined=StrictUndefined,  # noqa: S701
                      keep_trailing_newline=True)
    plan: list[tuple[Path, Path]] = []
    for f in sorted(src.rglob("*")):
        if f.is_dir():
            continue
        rel = f.relative_to(src)
        rel_out = Path(*(env.from_string(p).render(**context) for p in rel.parts))
        plan.append((rel, dest / str(rel_out).removesuffix(".j2")))
    clashes = [out for _, out in plan if out.exists()]
    if clashes:
        shown = ", ".join(str(p.relative_to(dest)) for p in clashes[:5])
        more = f" y {len(clashes) - 5} más" if len(clashes) > 5 else ""
        return ExecutionResult("skipped", f"plantilla {name} no aplicada: ya existen "
                                          f"{shown}{more}; no se sobrescribe")
    for rel, out in plan:
        out.parent.mkdir(parents=True, exist_ok=True)
        if rel.suffix == ".j2":
            out.write_text(env.get_template(rel.as_posix()).render(**context), encoding="utf-8")
        else:
            shutil.copyfile(src / rel, out)
    return ExecutionResult("done", f"plantilla {name}: {len(plan)} ficheros")


def execute(task: Task, decision: RouteDecision, backlog: Backlog, config: Config,
            root: Path, mode: str, llm: LLMRouter) -> ExecutionResult:
    """Ejecuta la tarea según el modo.

    plan      no ejecuta nada (solo enrutado)
    validate  no ejecuta; valida lo que ya existe (artefactos hechos por agentes o personas)
    live      ejecuta y después valida
    """
    if mode == "plan":
        return ExecutionResult("planned")
    if mode == "validate":
        return ExecutionResult("skipped", "modo validate: se valida el artefacto existente")

    kind, _, arg = decision.executor.partition(":")
    if decision.tier == "human" or kind == "human":
        return ExecutionResult("pending", "requiere a una persona")
    if kind in {"util", "classic_ml"}:
        if not task.run:
            return ExecutionResult("failed", f"{decision.executor} necesita 'run' en la tarea")
        return _run(task.run, root)
    if kind == "template":
        ctx = {"project": backlog.project, "package": backlog.project.replace("-", "_")}
        dest = root / backlog.project_dir / task.template_dest
        res = render_template(arg, dest, ctx, root)
        if res.status in {"done", "skipped"} and task.run:
            return _run(task.run, root)
        return res
    if kind == "llm":
        res = llm.complete(decision.tier, role_prompt(task.role), task_prompt(task, backlog))
        if task.output and res.text:
            out = root / task.output
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(res.text, encoding="utf-8")
        return ExecutionResult("done" if not res.dry_run else "planned", "", res.provider,
                               res.model, res.input_tokens, res.output_tokens, res.cost_eur)
    if kind == "agent_cli":
        tool = config.models["agent_cli"]["default"]
        model = config.models["agent_cli"]["models"][tool].get(decision.tier)
        tmpl = config.models["agent_cli"]["commands"][tool]
        prompt = (f"Usa el subagente {task.role.replace('_', '-')}. " + task_prompt(task, backlog))
        args = [a.replace("{prompt}", prompt).replace("{model}", str(model)) for a in tmpl]
        if llm.dry_run or shutil.which(args[0]) is None:
            return ExecutionResult("planned", f"{tool} con {model}", tool, model)
        proc = subprocess.run(args, cwd=root, capture_output=True, text=True, timeout=3600)  # noqa: S603
        return ExecutionResult("done" if proc.returncode == 0 else "failed",
                               proc.stdout[-300:], tool, model)
    return ExecutionResult("failed", f"ejecutor desconocido: {decision.executor}")
