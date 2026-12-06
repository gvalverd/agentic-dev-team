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
| T13 Calibración y coste frente a políticas triviales | `ai_evaluator.evals` | medium | `llm` | en `metrics.json`: decision.saving_vs_best_naive > 0; calibration_max_gap <= 0.1 |
| T17 Herramienta MCP predict_churn_risk | `ai_engineer.prompts_mcp` | medium | `agent_cli` | `python -m pytest examples/churn/project/tests -q -k mcp` devuelve 0 |
| T18 Entradas fuera de contrato e inyección | `ai_evaluator.red_teaming` | frontier | `llm` | `python -m pytest examples/churn/project/tests -q -k adversarial` devuelve 0 |
| T19 Límites de la probabilidad en extremos | `ai_evaluator.guardrails` | template | `template:ml_tabular` | `python -m pytest examples/churn/project/tests -q -k guardrail` devuelve 0 |
| T20 Latencia p95 de /predict | `qa.load_perf` | template | `template:ml_tabular` | en `perf.json`: p95_ms <= 200 |
| T15 Riesgos funcionales de la decisión | `manager.functional_risk` | medium | `llm` | secciones: Riesgo, Probabilidad, Impacto, Mitigación |
| T21 Reglas de seguridad y búsqueda de secretos | `reviewer_security.security_risk` | frontier | `llm` | `python -m ruff check examples/churn/project --select S` devuelve 0<br>ningún fichero con 3 patrones de secretos |
| T28 Suite completa del proyecto | `qa.run_tests` | none | `util:run_tests` | `python -m pytest examples/churn/project/tests -q` devuelve 0 |
| T22 Revisión de código del servicio | `reviewer_security.code_review` | frontier | `llm` | juez LLM, rúbrica `revision_codigo.yaml`, mínimo 4 |
| T29 Commits convencionales y CI | `devops.commits_ci` | none | `util:git_flow` | todos los commits siguen Conventional Commits<br>existen: `ci.yml` |
| T30 Informe de estado para negocio | `manager.docs_comms` | small | `llm` | secciones: Qué se ha hecho, Qué falta, Riesgos |


## Pruébalo

```bash
agentic run examples/churn/backlog.yaml --mode validate \
  --approvals examples/churn/approvals.yaml --log runs/local.jsonl
agentic report runs/local.jsonl
```

Rompe algo a propósito (sube el umbral de ROC-AUC a 0,90 en `config/roles.yaml`) y
mira cómo falla T11.
