# 6. Agentes en Claude Code, Codex y Cursor

## Una fuente de verdad, tres salidas

`config/roles.yaml` (tareas y validación) y `config/role_guides.yaml` (cómo trabaja
cada rol) generan los adaptadores con `python scripts/build_adapters.py`:

| Herramienta | Qué se genera | Dónde |
|---|---|---|
| Claude Code | Un **subagente** por rol | `adapters/claude-code/.claude/agents/*.md` |
| Codex | `AGENTS.md` con una sección por rol | `adapters/codex/AGENTS.md` |
| Cursor | Una **regla** por rol + una común | `adapters/cursor/.cursor/rules/*.mdc` |

Si cambias un rol, regeneras y las tres herramientas se actualizan a la vez.

## Claude Code por dentro

- **Subagentes** (`.claude/agents/<rol>.md`): ficheros Markdown con cabecera YAML
  (`name`, `description`, `tools`, `model`). Cada uno tiene su propio contexto, sus
  herramientas permitidas y su modelo. Los roles que solo revisan no tienen `Write`
  ni `Edit`.
- **Hooks** (`.claude/settings.json`): comandos que Claude Code ejecuta antes o
  después de usar una herramienta. Reciben un JSON por la entrada estándar.
  Si salen con código **2**, la acción se bloquea y el mensaje vuelve al agente.
  - `guard_bash.py` (antes de Bash): bloquea borrados masivos, push forzado o a main,
    ejecutar scripts descargados y leer `.env`.
  - `lint_changed.py` (después de editar): pasa `ruff` al fichero; si falla, el agente
    ve el error y lo corrige en el siguiente paso.
- **Comandos** (`.claude/commands/tarea.md`, `oleada.md`): atajos `/tarea T16` y
  `/oleada 9` con el procedimiento del equipo.
- **CLAUDE.md**: las reglas que el agente lee al empezar.

## Ejecución sin interfaz

El orquestador delega las tareas de código (`executor: agent_cli`) en la
herramienta en modo no interactivo, con el modelo que dictó el enrutador:

```
claude -p "Usa el subagente developer. <tarea y criterios>" --model claude-sonnet-5-5
codex exec -m <modelo> "<tarea y criterios>"
```

Los comandos y modelos por nivel se configuran en `config/models.yaml` (`agent_cli`).

## Pruébalo

```bash
scripts/install_adapter.sh claude-code /ruta/a/otro/proyecto
echo '{"tool_input":{"command":"git push origin main"}}' | python .claude/hooks/guard_bash.py; echo $?
```
