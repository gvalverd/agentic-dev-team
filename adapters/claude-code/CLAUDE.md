# CLAUDE.md: cómo trabaja el equipo en este repositorio

- No programes desde el chat sin una tarea: todo trabajo sale del backlog
  (`examples/<caso>/backlog.yaml`) y tiene rol, rama, entregable y validación.
- Usa el subagente del rol de la tarea (`.claude/agents/`). El modelo lo decide el
  enrutador (`agentic plan --why`), no la preferencia del momento.
- Antes de escribir código nuevo, mira si hay una plantilla (`templates/`) o una
  utilidad sin IA (`src/agentic_team/utils/`) que lo resuelva.
- Una rama por tarea; un worktree por agente cuando trabajan en paralelo.
- Commits con Conventional Commits y el ID de la tarea.
- Una tarea está terminada cuando `agentic run ... --mode validate --only <ID>` pasa.
  "Pendiente" (aprobación humana o juez LLM) no es "terminada".
- Los hooks de `.claude/settings.json` bloquean comandos peligrosos y pasan ruff
  tras cada edición: si te frenan, corrige; no los desactives.
