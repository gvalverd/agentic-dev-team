# 3. Backlog, dependencias y oleadas

## El backlog es la memoria de trabajo

En un equipo real vive en Jira. Aquí es un YAML (`examples/churn/backlog.yaml`)
que cualquier herramienta puede leer, versionado en Git. Cada tarea tiene:

| Campo | Para qué |
|---|---|
| `role`, `task` | Qué rol la hace y qué tarea del catálogo es (define nivel y validación) |
| `branch` | Rama de Git donde se trabaja |
| `depends_on` | Qué tiene que estar terminado antes |
| `risk`, `points`, `touches` | Señales para el enrutador |
| `output`, `run`, `template` | Entregable, comando determinista o plantilla |

## Validación del esquema con Pydantic

`Backlog.model_validate(...)` comprueba tipos, que las historias existan, que no
haya identificadores repetidos ni dependencias a tareas inexistentes, y que no
haya ciclos. Si algo falla, el backlog no se acepta: el error aparece antes de
gastar un token.

## Oleadas: ordenación topológica

Las dependencias forman un grafo dirigido sin ciclos. El algoritmo de Kahn
(`Backlog.waves()`) lo recorre por niveles:

1. Oleada 1: tareas sin dependencias.
2. Oleada 2: tareas cuyas dependencias están todas en oleadas anteriores.
3. Y así hasta terminar. Si en una vuelta no queda ninguna tarea lista, hay un ciclo.

Todas las tareas de una oleada **pueden ir en paralelo**. En el caso de churn,
34 tareas se ordenan en 13 oleadas; la más ancha tiene 5 tareas.

## Pruébalo

```bash
agentic plan examples/churn/backlog.yaml
agentic branches examples/churn/backlog.yaml
```

Añade una dependencia circular (T05 que dependa de T08) y vuelve a ejecutar.
