# 7. Ramas en paralelo y worktrees

## Una rama por tarea

Cada tarea del backlog declara su `branch`. Varias tareas de una misma historia
pueden compartir rama si son secuenciales (T08 y T09 en `feat/datos`).

## Worktrees: un agente por carpeta

`git worktree add ../wt/feat-api feat/api` crea **otra carpeta** con la rama
`feat/api`, compartiendo el mismo repositorio. Así dos agentes trabajan a la vez
sin pisarse ficheros ni cambiar de rama el uno al otro.

```bash
agentic branches examples/churn/backlog.yaml --create --worktrees ../wt
git worktree list
```

## Orden de fusión

Las ramas se fusionan **por oleadas**: primero las de la oleada 1, después las de
la 2, etc. Así cada rama parte de una base que ya tiene sus dependencias. En el
historial de este repositorio se ve con:

```bash
git log --graph --oneline --all
```

## Conventional Commits

Formato `tipo(ámbito): descripción`, con tipos `feat`, `fix`, `docs`, `test`,
`refactor`, `chore`, `ci`, `build`, `perf`, `style`. Permite generar notas de
versión y saber qué cambió sin leer el código. El validador
`conventional_commits` lo comprueba en la tarea T29; los mensajes de fusión
automáticos (`Merge …`) se ignoran.
