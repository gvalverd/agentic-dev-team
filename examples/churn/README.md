# Caso de uso: churn, de arriba abajo

Cómo se resuelve un caso real con el equipo de agentes, paso a paso. Todo lo de
esta carpeta sale de una petición de tres frases ([`00-brief.md`](00-brief.md)).

## Paso 1. Definición (antes de tocar Jira)

| Tarea | Rol | Nivel | Entregable |
|---|---|---|---|
| T01 | Producto | frontier | [Documento funcional](docs/01-documento-funcional.md) |
| T02 | Producto | frontier | [Historias con criterios](docs/02-historias-de-usuario.md) |
| T03 | Producto | medium | [Backlog](backlog.yaml): 8 historias, 38 tareas |
| T04 | Gestión | ML clásico | Previsión de plazo: `project/reports/forecast.json` |

T01 y T02 quedan **pendientes** hasta que una persona las apruebe en
[`approvals.yaml`](approvals.yaml).

## Paso 2. Arquitectura desde plantilla

| Tarea | Rol | Nivel | Entregable |
|---|---|---|---|
| T05 | Arquitecto de software | plantilla | `project/` generado con `templates/ml_tabular` |
| T06 | Arquitecto de datos | frontier | [Modelo de datos](docs/03-modelo-de-datos.md) |
| T07 | Arquitecto de software | frontier | [ADR 0001: misma lógica para API y MCP](docs/adr/0001-api-y-mcp.md) |

## Paso 3. Estructura de carpetas del proyecto

```
project/
  project.yaml            configuración del caso: columnas, objetivo, sensibles, supuestos
  src/churn/
    settings.py           lee project.yaml
    data.py, quality.py   ingesta, esquema, limpieza, informe de calidad      (T08, T09)
    features.py           variables, sin identificadores ni atributos sensibles (T11)
    train.py              comparación con validación cruzada, métricas         (T11)
    decision.py           de la probabilidad a la decisión de contacto         (T12, T13)
    schema.py, service.py contrato Pydantic y puntuación compartida            (T16)
    api.py                API REST con FastAPI                                  (T16)
    mcp_server.py         herramienta MCP para agentes                         (T17)
    perf.py               latencia p50 y p95                                    (T20)
    compliance.py         comprueba el modelo guardado                         (T23)
  tests/                  datos sintéticos; CRITERIOS.md enlaza criterio → test (T10)
  reports/                data_quality, metrics, perf, compliance, complexity, forecast
  observability/          Elastic + Filebeat + Grafana desde plantilla         (T26, T27)
```

## Paso 4. Ramas en paralelo

`agentic branches examples/churn/backlog.yaml` agrupa las ramas por oleada. Las de
una misma oleada se trabajan a la vez, cada una en su worktree, y se fusionan por
orden de oleada.

```mermaid
gitGraph
  commit id: "orquestador"
  branch docs/definicion
  commit id: "T01-T04"
  checkout main
  merge docs/definicion
  branch chore/plantilla
  commit id: "T05"
  checkout main
  branch docs/modelo-datos
  commit id: "T06"
  checkout main
  branch docs/adr
  commit id: "T07"
  checkout main
  merge chore/plantilla
  merge docs/modelo-datos
  merge docs/adr
  branch feat/datos
  commit id: "T08-T09"
  checkout main
  merge feat/datos
  branch feat/modelo
  commit id: "T11-T13"
  checkout main
  merge feat/modelo
  branch feat/api
  commit id: "T16"
  checkout main
  merge feat/api
  branch feat/mcp
  commit id: "T17"
  checkout main
  branch test/adversarial
  commit id: "T18-T19"
  checkout main
  merge feat/mcp
  merge test/adversarial
```

(Versión simplificada; el historial completo se ve con `git log --graph --oneline --all`.)

## Paso 5. Ejecución y validación

```bash
pip install -e ../..[dev] && pip install -e "project[dev]"     # desde examples/churn
python -m churn.data && python -m churn.quality && python -m churn.train
python -m churn.perf && python -m churn.compliance
cd ../.. && agentic run examples/churn/backlog.yaml --mode validate \
  --approvals examples/churn/approvals.yaml --log runs/churn-validate.jsonl
agentic report runs/churn-validate.jsonl
```

Cómo se valida cada una de las 38 tareas: [`docs/aprende/08-validacion.md`](../../docs/aprende/08-validacion.md).
Estado final y lectura de resultados: [`docs/05-estado.md`](docs/05-estado.md) y
[`docs/07-informe-ejecucion.md`](docs/07-informe-ejecucion.md).

## Paso 6. Qué acción para qué cliente (HU-07)

| Tarea | Rol | Nivel | Entregable |
|---|---|---|---|
| T35 | Desarrollo | frontier | `ltv.py`: valor del cliente con la probabilidad mensual de baja |
| T36 | Ingeniería de IA | frontier | `uplift.py`: experimento simulado, aprendices, política, IPS |
| T37 | Evaluación de IA | medium | [Diseño del experimento real](docs/09-diseno-experimento.md) |
| T38 | Cumplimiento | frontier | [Riesgos de IA](docs/10-riesgos-ia.md), con la guía basada en el MIT AI Incident Tracker |

## Paso 7. Publicación en Kaggle

El notebook *Predicting is not deciding* se genera desde el código del proyecto y se
comprueba que reproduce las mismas métricas antes de subirlo, en privado, con la CLI
de Kaggle. Detalle y pasos: [`kaggle/README.md`](kaggle/README.md).
