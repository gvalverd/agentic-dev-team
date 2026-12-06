"""Genera los adaptadores para Claude Code, Codex y Cursor desde config/.

Una sola fuente de verdad (roles.yaml + role_guides.yaml) y tres salidas:
  adapters/claude-code/.claude/agents/<rol>.md   subagentes de Claude Code
  adapters/codex/AGENTS.md                       instrucciones para Codex
  adapters/cursor/.cursor/rules/<rol>.mdc        reglas de Cursor
"""

from __future__ import annotations

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
ROLES = yaml.safe_load((ROOT / "config/roles.yaml").read_text(encoding="utf-8"))["roles"]
GUIDES = yaml.safe_load((ROOT / "config/role_guides.yaml").read_text(encoding="utf-8"))

READ_TOOLS = "Read, Grep, Glob, Bash"
WRITE_TOOLS = "Read, Write, Edit, Grep, Glob, Bash"


def slug(role: str) -> str:
    return role.replace("_", "-")


def task_table(role: str) -> str:
    rows = ["| Tarea | Nivel | Cómo se valida |", "|---|---|---|"]
    for key, t in ROLES[role]["tasks"].items():
        vals = ", ".join(v["type"] for v in t.get("validators", []))
        rows.append(f"| {t['name']} (`{role}.{key}`) | {t['tier']} | {vals} |")
    return "\n".join(rows)


COMMON = """
Reglas comunes:
- Trabajas en la rama y la carpeta (worktree) de tu tarea; no tocas otras.
- Antes de dar la tarea por terminada, ejecuta su validación:
  `agentic run examples/<caso>/backlog.yaml --mode validate --only <ID>`
- Si una validación falla dos veces, para y explica por qué: el orquestador escalará.
- La memoria del equipo está en Git (código), el backlog (tareas) y docs/ (decisiones).
  No dependas de lo que recuerdes de la conversación.
"""


def claude_agents() -> None:
    out = ROOT / "adapters/claude-code/.claude/agents"
    out.mkdir(parents=True, exist_ok=True)
    for role, data in ROLES.items():
        g = GUIDES[role]
        tools = WRITE_TOOLS if g["writes"] else READ_TOOLS
        body = (f"---\nname: {slug(role)}\n"
                f"description: {data['name']}. {data['purpose']} "
                f"Úsalo para tareas {role}.* del backlog.\n"
                f"tools: {tools}\nmodel: {g['model']}\n---\n\n"
                f"Eres el rol **{data['name']}** de un equipo de desarrollo orquestado.\n\n"
                f"{g['guide'].strip()}\n\n## Tus tareas y su validación\n\n{task_table(role)}\n"
                f"{COMMON}")
        (out / f"{slug(role)}.md").write_text(body, encoding="utf-8")


def codex_agents_md() -> None:
    parts = ["# AGENTS.md\n",
             "Instrucciones para Codex (y cualquier herramienta que lea AGENTS.md).\n",
             "Cada tarea del backlog indica su rol. Actúa según la sección de ese rol.\n",
             COMMON]
    for role, data in ROLES.items():
        parts.append(f"\n## Rol: {data['name']} (`{role}`)\n\n{GUIDES[role]['guide'].strip()}\n\n"
                     f"{task_table(role)}\n")
    out = ROOT / "adapters/codex"
    out.mkdir(parents=True, exist_ok=True)
    (out / "AGENTS.md").write_text("\n".join(parts), encoding="utf-8")


def cursor_rules() -> None:
    out = ROOT / "adapters/cursor/.cursor/rules"
    out.mkdir(parents=True, exist_ok=True)
    (out / "00-equipo.mdc").write_text(
        "---\ndescription: Reglas comunes del equipo orquestado\nalwaysApply: true\n---\n"
        + COMMON, encoding="utf-8")
    for role, data in ROLES.items():
        (out / f"{slug(role)}.mdc").write_text(
            f"---\ndescription: Rol {data['name']}. {data['purpose']}\nalwaysApply: false\n---\n\n"
            f"{GUIDES[role]['guide'].strip()}\n\n{task_table(role)}\n", encoding="utf-8")


if __name__ == "__main__":
    claude_agents()
    codex_agents_md()
    cursor_rules()
    print("Adaptadores generados en adapters/")
