# 2. Definición: documento funcional, historias y backlog

## Por qué un agente distinto y con modelo grande

Definir es la fase donde un error sale más caro: todo lo demás se construye
encima. Por eso el rol `product` usa el nivel `frontier` y tiene un **suelo**
en `config/routing.yaml` (nunca baja de nivel). También es la única fase con
**aprobación humana obligatoria** antes de crear tareas.

## Los tres entregables

| Entregable | Fichero del caso | Cómo se valida |
|---|---|---|
| Documento funcional | `examples/churn/docs/01-documento-funcional.md` | 8 secciones obligatorias + juez LLM + aprobación |
| Historias de usuario | `examples/churn/docs/02-historias-de-usuario.md` | rúbrica INVEST + aprobación |
| Backlog | `examples/churn/backlog.yaml` | esquema Pydantic + sin ciclos |

## Historias INVEST

Una buena historia es **I**ndependiente, aporta **V**alor, es **E**stimable,
pe**S**queña (aquí, ≤ 8 puntos) y **T**esteable. La rúbrica
`config/rubrics/historias_invest.yaml` convierte cada letra en una pregunta de sí o no.

## Criterios Dado / Cuando / Entonces

Es el formato *Gherkin*. Obliga a escribir criterios comprobables:

> Dado un valor fuera de contrato, cuando se llama a /predict, entonces se responde 422.

El modelo `Story` de `src/agentic_team/backlog.py` **rechaza** criterios que no
tengan las tres partes. Y QA convierte cada criterio en un test
(`examples/churn/project/tests/CRITERIOS.md`).

## Aprobación humana

`examples/churn/approvals.yaml` registra quién aprobó qué. Mientras diga
`pendiente`, la tarea queda **pendiente** aunque pase todo lo demás. Pendiente no
es terminada.

## Pruébalo

Cambia `pendiente` por tu nombre en `approvals.yaml` para T01 y ejecuta:

```bash
agentic run examples/churn/backlog.yaml --mode validate --only T01 \
  --approvals examples/churn/approvals.yaml
```
