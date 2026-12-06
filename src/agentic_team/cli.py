"""Línea de comandos: agentic catalog | plan | explain | run | report | branches."""

from __future__ import annotations

import argparse
import subprocess  # noqa: S404
from collections import defaultdict
from pathlib import Path

from .backlog import load_backlog
from .config import load_config
from .orchestrator import Orchestrator
from .router import route
from .telemetry import Telemetry, read_events

ICON = {"passed": "OK ", "failed": "XX ", "pending": ".. ", "planned": "-> ", "skipped": "-- "}


def cmd_catalog(a: argparse.Namespace) -> None:
    cfg = load_config(a.config)
    for spec in cfg.catalog():
        vals = ", ".join(v["type"] for v in spec.validators)
        print(f"{spec.ref:<40} {spec.tier:<10} {spec.executor:<28} {vals}")


def cmd_plan(a: argparse.Namespace) -> None:
    cfg, bl = load_config(a.config), load_backlog(a.backlog)
    for i, wave in enumerate(bl.waves(), start=1):
        print(f"\nOleada {i} ({len(wave)} tareas en paralelo)")
        for t in wave:
            d = route(t, cfg)
            print(f"  {t.id:<5} {d.tier:<10} {t.role + '.' + t.task:<38} rama {t.branch}")
            if a.why:
                for r in d.reasons:
                    print(f"           · {r}")


def describe_validator(v: dict, fill) -> str:
    kind = v["type"]
    if kind == "command":
        return f"`{fill(v['run'])}` devuelve 0"
    if kind == "metric_threshold":
        checks = "; ".join(f"{c['key']} {c['op']} {c['value']}" for c in v["checks"])
        return f"en `{fill(v['path']).split('/')[-1]}`: {checks}"
    if kind == "markdown_sections":
        return "secciones: " + ", ".join(v["sections"])
    if kind == "file_exists":
        return "existen: " + ", ".join(f"`{fill(p).split('/')[-1]}`" for p in v["paths"])
    if kind == "llm_judge":
        return f"juez LLM, rúbrica `{v['rubric'].split('/')[-1]}`, mínimo {v['min_score']}"
    if kind == "human_approval":
        return "aprobación humana registrada"
    if kind == "regex_absent":
        return f"ningún fichero con {len(v['patterns'])} patrones de secretos"
    if kind == "conventional_commits":
        return "todos los commits siguen Conventional Commits"
    if kind == "backlog_schema":
        return "esquema del backlog válido, dependencias sin ciclos"
    return kind


def cmd_explain(a: argparse.Namespace) -> None:
    cfg, bl = load_config(a.config), load_backlog(a.backlog)
    lines = ["| Tarea | Rol y tarea | Nivel | Ejecuta | Se valida con |", "|---|---|---|---|---|"]
    for t in [t for w in bl.waves() for t in w]:
        d = route(t, cfg)
        spec = cfg.task_spec(t.role, t.task)
        values = {"id": t.id, "output": t.output or "", "project_dir": bl.project_dir,
                  "branch": t.branch, "base": bl.base_branch, "template": t.template or "",
                  "commit_range": t.commit_range or ""}

        def fill(text: str, values: dict = values) -> str:
            for k, v in values.items():
                text = text.replace("{" + k + "}", str(v))
            return text

        vals = "<br>".join(describe_validator(v, fill) for v in spec.validators)
        lines.append(f"| {t.id} {t.title} | `{spec.ref}` | {d.tier} | `{d.executor}` | {vals} |")
    text = "\n".join(lines) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    print(text)


def cmd_run(a: argparse.Namespace) -> None:
    cfg, bl = load_config(a.config), load_backlog(a.backlog)
    root = Path(a.root).resolve()
    tel = Telemetry(a.log)
    orch = Orchestrator(cfg, bl, root, a.mode, tel, Path(a.approvals) if a.approvals else None)
    only = set(a.only.split(",")) if a.only else None
    outcomes = orch.run(only)
    for o in outcomes:
        print(f"{ICON.get(o.status, '?? ')}{o.task_id:<8} {o.tier:<10} intentos={o.attempts}")
        for r in o.validations:
            print(f"      {ICON.get(r.status, '?? ')}{r.validator:<22} {r.detail[:110]}")
    counts = defaultdict(int)
    for o in outcomes:
        counts[o.status] += 1
    print("\nResumen:", dict(counts), "| traza:", a.log, "| run_id:", tel.run_id)
    if a.strict and counts.get("failed"):
        raise SystemExit(1)


def cmd_report(a: argparse.Namespace) -> None:
    events = [e for e in read_events(a.log) if not a.run or e["labels"]["run_id"] == a.run]
    last: dict[str, dict] = {}
    for e in events:
        if e["event"]["action"] == "validate":
            last[e["task"]["id"]] = e
    by_tier: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for e in last.values():
        by_tier[e["route"]["tier"]][e["outcome"]] += 1
    tokens = sum(e["tokens"]["input"] + e["tokens"]["output"] for e in events
                 if e["event"]["action"] == "execute")
    lines = ["# Informe de ejecución", "", "| Nivel | Tareas | Pasan | Pendientes | Fallan |",
             "|---|---|---|---|---|"]
    order = ["none", "template", "classic_ml", "small", "medium", "frontier", "human"]
    for tier in sorted(by_tier, key=lambda t: order.index(t) if t in order else 99):
        c = by_tier[tier]
        lines.append(f"| {tier} | {sum(c.values())} | {c['passed']} | {c['pending']} "
                     f"| {c['failed']} |")
    total = len(last)
    no_llm = sum(sum(by_tier[t].values()) for t in ("none", "template", "classic_ml"))
    lines += ["", f"Tareas validadas: {total}. Sin llamar a ningún LLM: {no_llm} "
              f"({round(100 * no_llm / total) if total else 0} %).",
              f"Tokens registrados en esta traza: {tokens}."]
    text = "\n".join(lines) + "\n"
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    print(text)


def cmd_branches(a: argparse.Namespace) -> None:
    bl = load_backlog(a.backlog)
    for i, wave in enumerate(bl.waves(), start=1):
        print(f"Oleada {i}: " + ", ".join(sorted({t.branch for t in wave})))
    if a.create:
        for t in bl.tasks:
            subprocess.run(["git", "branch", t.branch, bl.base_branch], check=False)  # noqa: S603,S607
        print("Ramas creadas (las que no existían).")
    if a.worktrees:
        base = Path(a.worktrees)
        for t in bl.tasks:
            path = base / t.branch.replace("/", "-")
            subprocess.run(["git", "worktree", "add", str(path), t.branch], check=False)  # noqa: S603,S607
        print(f"Worktrees en {base}: un agente por carpeta, sin pisarse.")


def main() -> None:
    ap = argparse.ArgumentParser(prog="agentic", description=__doc__)
    ap.add_argument("--config", default=None, help="carpeta de configuración")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("catalog", help="roles, tareas, niveles y validadores")
    p.set_defaults(fn=cmd_catalog)

    p = sub.add_parser("plan", help="oleadas y nivel de cada tarea")
    p.add_argument("backlog")
    p.add_argument("--why", action="store_true", help="muestra los motivos del enrutado")
    p.set_defaults(fn=cmd_plan)

    p = sub.add_parser("explain", help="tabla de cada tarea con su nivel y su validación")
    p.add_argument("backlog")
    p.add_argument("--out")
    p.set_defaults(fn=cmd_explain)

    p = sub.add_parser("run", help="ejecuta o valida el backlog")
    p.add_argument("backlog")
    p.add_argument("--mode", choices=["plan", "validate", "live"], default="validate")
    p.add_argument("--root", default=".")
    p.add_argument("--only", help="ids separados por comas")
    p.add_argument("--approvals")
    p.add_argument("--log", default="runs/run.jsonl")
    p.add_argument("--strict", action="store_true", help="sale con error si alguna tarea falla")
    p.set_defaults(fn=cmd_run)

    p = sub.add_parser("report", help="resumen por nivel a partir de la traza")
    p.add_argument("log")
    p.add_argument("--run")
    p.add_argument("--out")
    p.set_defaults(fn=cmd_report)

    p = sub.add_parser("branches", help="plan de ramas y worktrees")
    p.add_argument("backlog")
    p.add_argument("--create", action="store_true")
    p.add_argument("--worktrees")
    p.set_defaults(fn=cmd_branches)

    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
