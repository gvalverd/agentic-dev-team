# 8. Validación de cada tarea

Una tarea está terminada cuando **pasa su validación**, no cuando el agente dice que
ha terminado. Este es el corazón del sistema.

## Jerarquía de validadores

De más fiable y barato a menos:

1. **Deterministas**: tests, linters, esquemas, búsqueda de secretos. Siempre dan el
   mismo resultado. Se usan siempre que se puede.
2. **Umbrales de métricas** sobre ficheros JSON que produce el propio proyecto.
3. **Juez LLM con rúbrica cerrada**: para lo que no se puede medir con código
   (calidad de un documento, de una revisión). Preguntas de sí/no, no notas del 1 al 10.
4. **Aprobación humana**: para lo que tiene consecuencias de negocio o legales.

## Los 9 validadores (`src/agentic_team/validators/core.py`)

| Tipo | Pasa si… | Ejemplo en el caso |
|---|---|---|
| `command` | el comando devuelve 0 | `pytest -k contract`, `ruff --select S` |
| `file_exists` | los ficheros existen y no están vacíos | estructura de la plantilla |
| `markdown_sections` | el documento tiene las secciones obligatorias | documento funcional, ADR |
| `metric_threshold` | cada métrica cumple su umbral | ROC-AUC ≥ 0,80, p95 ≤ 200 ms |
| `regex_absent` | ningún fichero contiene patrones prohibidos | claves de API, tokens |
| `conventional_commits` | todos los commits siguen el formato | historial completo |
| `backlog_schema` | el backlog es válido y sin ciclos | backlog del caso |
| `llm_judge` | el juez da al menos la puntuación mínima | historias INVEST ≥ 4/5 |
| `human_approval` | hay aprobación registrada | documento funcional |

## Estados

- `passed`: se cumple.
- `failed`: no se cumple. En modo `live`, el orquestador reintenta y escala.
- `pending`: falta algo externo (aprobación o juez sin modelo disponible).
  **Pendiente no es terminado.**
- Un validador que lanza un error cuenta como `failed`, nunca como `passed`.

## Un ejemplo de validación que salvó un error

Al añadir la historia HU-06, el esquema del backlog rechazó un criterio que empezaba
por "Dada la narrativa…": la comprobación solo aceptaba "Dado". Era el validador el que
estaba mal, no el criterio. Se corrigió para aceptar "Dado, Dada, Dados, Dadas" y se
añadió un test. Así se mejora el sistema: cada fallo deja un test.

## Por qué el evaluador no es quien construye

El rol `ai_evaluator` escribe las pruebas adversariales y mide la calibración; el
rol `ai_engineer` construye. Es la misma lógica que la revisión de código: quien
hace algo es el peor juez de sus propios fallos.

## Tabla completa del caso de churn

Generada con `agentic explain examples/churn/backlog.yaml`:

| Tarea | Rol y tarea | Nivel | Ejecuta | Se valida con |
|---|---|---|---|---|
| T01 Documento funcional desde el brief | `product.functional_doc` | frontier | `llm` | secciones: Objetivo, Alcance, Usuarios, Requisitos funcionales, Requisitos no funcionales, Datos, Riesgos, Métricas de éxito<br>juez LLM, rúbrica `documento_funcional.yaml`, mínimo 4<br>aprobación humana registrada |
| T02 Historias con criterios Dado/Cuando/Entonces | `product.user_stories` | frontier | `llm` | secciones: HU-<br>juez LLM, rúbrica `historias_invest.yaml`, mínimo 4<br>aprobación humana registrada |
| T03 Desglose en tareas con rol, rama y dependencias | `product.backlog` | medium | `llm` | esquema del backlog válido, dependencias sin ciclos |
| T04 Previsión de plazo (Monte Carlo) | `manager.forecast` | classic_ml | `classic_ml:forecast` | en `forecast.json`: p80_days >= 0 |
| T05 Aplicar la plantilla ml_tabular | `software_architect.choose_template` | template | `template:ml_tabular` | existen: `pyproject.toml`, `src`, `tests` |
| T06 Diccionario y datos sensibles | `data_architect.data_model` | frontier | `llm` | secciones: Entidades, Diccionario, Datos sensibles |
| T07 ADR: misma lógica para API y MCP | `software_architect.adr` | frontier | `llm` | secciones: Contexto, Decisión, Alternativas, Consecuencias<br>juez LLM, rúbrica `adr.yaml`, mínimo 4 |
| T08 Descarga y contrato del CSV | `data_engineer.ingest` | template | `template:ml_tabular` | `python -m pytest examples/churn/project/tests -q -k ingest` devuelve 0 |
| T10 Tests desde los criterios con datos sintéticos | `qa.define_tests` | medium | `agent_cli` | `python -m pytest examples/churn/project/tests -q --collect-only` devuelve 0 |
| T24 Clasificación AI Act y base legal | `compliance.ai_act_gdpr` | frontier | `llm` | secciones: Clasificación de riesgo, Base legal, Datos sensibles, Supervisión humana, Transparencia<br>aprobación humana registrada |
| T25 Versiones mínimas y licencias | `developer.dependencies` | none | `util:check_dependencies` | `python -m agentic_team.utils.deps examples/churn/project/pyproject.toml` devuelve 0 |
| T26 Elastic, Filebeat y Grafana desde plantilla | `devops.infra_as_code` | template | `template:observability` | existen: `docker-compose.yml`, `filebeat.yml` |
| T09 Limpieza e informe de calidad | `data_engineer.validate_clean` | none | `util:profile_data` | `python -m pytest examples/churn/project/tests -q -k schema` devuelve 0<br>en `data_quality.json`: duplicated_ids == 0; max_null_rate_after_cleaning <= 0.0 |
| T27 Panel de Grafana del equipo de agentes | `devops.monitoring` | small | `llm` | existen: `agentic.json` |
| T11 Comparar dummy, logística y gradient boosting | `ai_engineer.train_ml` | template | `template:ml_tabular` | en `metrics.json`: best.cv_roc_auc_mean >= 0.8; lift_over_dummy_roc_auc >= 0.25; best.cv_roc_auc_std <= 0.03; best.test_brier <= 0.16 |
| T12 Regla de contacto por coste y valor del cliente | `developer.complex_code` | frontier | `agent_cli` | `python -m ruff check examples/churn/project` devuelve 0<br>`python -m pytest examples/churn/project/tests -q` devuelve 0 |
| T14 Informe de complejidad | `reviewer_security.refactor_detection` | none | `util:complexity_report` | en `complexity.json`: max_function_lines <= 60 |
| T16 Contrato Pydantic y API FastAPI | `software_architect.api_contract` | medium | `agent_cli` | `python -m pytest examples/churn/project/tests -q -k contract` devuelve 0 |
| T23 Atributos sensibles en el modelo guardado | `compliance.personal_data` | none | `util:pii_scan` | en `compliance.json`: sensitive_features_in_model == 0 |
| T35 Valor del cliente (LTV) con la probabilidad mensual de baja | `developer.complex_code` | frontier | `agent_cli` | `python -m ruff check examples/churn/project` devuelve 0<br>`python -m pytest examples/churn/project/tests -q` devuelve 0 |
| T13 Calibración y coste frente a políticas triviales | `ai_evaluator.evals` | medium | `llm` | en `metrics.json`: decision.saving_vs_best_naive > 0; calibration_max_gap <= 0.1 |
| T17 Herramienta MCP predict_churn_risk | `ai_engineer.prompts_mcp` | medium | `agent_cli` | `python -m pytest examples/churn/project/tests -q -k mcp` devuelve 0 |
| T18 Entradas fuera de contrato e inyección | `ai_evaluator.red_teaming` | frontier | `llm` | `python -m pytest examples/churn/project/tests -q -k adversarial` devuelve 0 |
| T19 Límites de la probabilidad en extremos | `ai_evaluator.guardrails` | template | `template:ml_tabular` | `python -m pytest examples/churn/project/tests -q -k guardrail` devuelve 0 |
| T20 Latencia p95 de /predict | `qa.load_perf` | template | `template:ml_tabular` | en `perf.json`: p95_ms <= 200 |
| T36 Experimento simulado, aprendices de uplift y política por cliente | `ai_engineer.uplift` | frontier | `agent_cli` | `python -m pytest examples/churn/project/tests -q -k uplift` devuelve 0<br>en `uplift.json`: uplift_vs_churn_targeting_eur > 0; policy_value_eur.uplift_estimado > 0; sleeping_dogs_contacted.uplift_estimado <= 0; fairness.nobody_below_standard_service == True |
| T15 Riesgos funcionales de la decisión | `manager.functional_risk` | medium | `llm` | secciones: Riesgo, Probabilidad, Impacto, Mitigación |
| T21 Reglas de seguridad y búsqueda de secretos | `reviewer_security.security_risk` | frontier | `llm` | `python -m ruff check examples/churn/project --select S` devuelve 0<br>ningún fichero con 3 patrones de secretos |
| T28 Suite completa del proyecto | `qa.run_tests` | none | `util:run_tests` | `python -m pytest examples/churn/project/tests -q` devuelve 0 |
| T37 Diseño del experimento aleatorio real | `ai_evaluator.experiment_design` | medium | `llm` | secciones: Hipótesis, Brazos, Asignación aleatoria, Tamaño de muestra, Métrica principal, Grupo de control, Análisis, Ética<br>en `uplift.json`: experiment_design.customers_per_arm > 0 |
| T38 Riesgos de IA de las acciones por cliente | `compliance.ai_risk` | frontier | `llm` | secciones: Delimitación del sistema, Escenarios, Fichas de riesgo, Riesgos de ejecución, Plan de validación, Limitaciones<br>aprobación humana registrada |
| T22 Revisión de código del servicio | `reviewer_security.code_review` | frontier | `llm` | juez LLM, rúbrica `revision_codigo.yaml`, mínimo 4 |
| T31 Narrativa del notebook: de la predicción a la decisión | `product.publication_narrative` | medium | `llm` | secciones: Predicting is not deciding, Validating, Calibration, decision, Sensitivity, team of agents, Limitations<br>juez LLM, rúbrica `publicacion.yaml`, mínimo 4<br>aprobación humana registrada |
| T29 Commits convencionales y CI | `devops.commits_ci` | none | `util:git_flow` | todos los commits siguen Conventional Commits<br>existen: `ci.yml` |
| T32 Notebook autocontenido generado desde el código | `developer.notebook` | none | `util:build_notebook` | `python examples/churn/kaggle/check_notebook.py` devuelve 0<br>en `kaggle_check.json`: error_outputs == 0; max_abs_diff <= 0.001 |
| T33 Licencia y atribución de datos y código | `compliance.license_attribution` | none | `util:license_check` | secciones: Licencia y atribución<br>aprobación humana registrada |
| T30 Informe de estado para negocio | `manager.docs_comms` | small | `llm` | secciones: Qué se ha hecho, Qué falta, Riesgos |
| T34 Subida privada con la CLI de Kaggle | `devops.publish_kaggle` | none | `util:kaggle_push` | existen: `kernel-metadata.json`, `predicting-is-not-deciding.ipynb`<br>ningún fichero con 2 patrones de secretos<br>aprobación humana registrada |

## Pruébalo

```bash
agentic run examples/churn/backlog.yaml --mode validate \
  --approvals examples/churn/approvals.yaml --log runs/local.jsonl
agentic report runs/local.jsonl
```

Rompe algo a propósito (sube el umbral de ROC-AUC a 0,90 en `config/roles.yaml`) y
mira cómo falla T11.
