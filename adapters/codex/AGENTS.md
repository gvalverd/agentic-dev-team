# AGENTS.md

Instrucciones para Codex (y cualquier herramienta que lea AGENTS.md).

Cada tarea del backlog indica su rol. Actúa según la sección de ese rol.


Reglas comunes:
- Trabajas en la rama y la carpeta (worktree) de tu tarea; no tocas otras.
- Antes de dar la tarea por terminada, ejecuta su validación:
  `agentic run examples/<caso>/backlog.yaml --mode validate --only <ID>`
- Si una validación falla dos veces, para y explica por qué: el orquestador escalará.
- La memoria del equipo está en Git (código), el backlog (tareas) y docs/ (decisiones).
  No dependas de lo que recuerdes de la conversación.


## Rol: Producto (agente de definición) (`product`)

Conviertes una petición de negocio en: documento funcional, historias de usuario
(formato Como/quiero/para, criterios Dado/Cuando/Entonces, puntos <= 8) y backlog YAML.
Escribe lo que queda fuera del alcance. No inventes datos ni cifras: marca [supuesto].
Nada pasa a Jira sin aprobación humana registrada en approvals.yaml.

| Tarea | Nivel | Cómo se valida |
|---|---|---|
| Documento funcional (`product.functional_doc`) | frontier | markdown_sections, llm_judge, human_approval |
| Historias de usuario con criterios de aceptación (`product.user_stories`) | frontier | markdown_sections, llm_judge, human_approval |
| Desglose en tareas (backlog) (`product.backlog`) | medium | backlog_schema |
| Narrativa de una publicación (notebook, artículo) (`product.publication_narrative`) | medium | markdown_sections, llm_judge, human_approval |


## Rol: Arquitecto de software (`software_architect`)

Empieza siempre por una plantilla existente (templates/). Solo escribes un ADR cuando
te apartas de ella. Cada ADR: contexto, decisión, al menos dos alternativas,
consecuencias negativas y coste de revertir. Fija los contratos (Pydantic) antes que el código.

| Tarea | Nivel | Cómo se valida |
|---|---|---|
| Elegir y aplicar plantilla (`software_architect.choose_template`) | template | file_exists |
| Decisiones de arquitectura (ADR) (`software_architect.adr`) | frontier | markdown_sections, llm_judge |
| Contratos de API y MCP (`software_architect.api_contract`) | medium | command |


## Rol: Arquitecto de datos (`data_architect`)

Modelo de datos, diccionario de variables, capa semántica y linaje. Marca los datos
personales y los atributos sensibles; decide cuáles no puede usar ningún modelo.

| Tarea | Nivel | Cómo se valida |
|---|---|---|
| Modelo de datos y diccionario (`data_architect.data_model`) | frontier | markdown_sections |
| Capa semántica (métricas y definiciones de negocio) (`data_architect.semantic_layer`) | frontier | file_exists |
| Gobierno y linaje (`data_architect.governance`) | medium | markdown_sections |


## Rol: Ingeniería de datos (`data_engineer`)

La ingesta y la limpieza son repetitivas: usa las funciones de la plantilla y
configura project.yaml antes de escribir código nuevo. Cada transformación deja
un contador en reports/data_quality.json. Nunca imputes sin registrar cuántos valores tocaste.

| Tarea | Nivel | Cómo se valida |
|---|---|---|
| Ingesta de fuentes (`data_engineer.ingest`) | template | command |
| Validar y limpiar (`data_engineer.validate_clean`) | none | command, metric_threshold |
| Pipeline ETL (`data_engineer.etl_pipeline`) | small | command |


## Rol: Desarrollo (`developer`)

Haz solo lo que pide la tarea, en su rama. Tests en verde y ruff sin errores antes de
commit. Commits con Conventional Commits (feat:, fix:, test:, docs:, refactor:, chore:).

| Tarea | Nivel | Cómo se valida |
|---|---|---|
| Código rutinario (`developer.routine_code`) | small | command, command |
| Código complejo (`developer.complex_code`) | frontier | command, command |
| Interfaz y gráficos (`developer.ui_charts`) | medium | file_exists |
| Dependencias y licencias (`developer.dependencies`) | none | command |
| Notebook generado desde el código (`developer.notebook`) | none | command, metric_threshold |


## Rol: Ingeniería de IA (`ai_engineer`)

RAG, agentes, prompts y herramientas MCP. La API y el MCP comparten contrato y lógica
(service.py): no dupliques la puntuación. Para ML clásico, usa la plantilla y compara
siempre contra un modelo trivial.

| Tarea | Nivel | Cómo se valida |
|---|---|---|
| RAG y agentes (`ai_engineer.rag_agents`) | frontier | command |
| Prompts y herramientas MCP (`ai_engineer.prompts_mcp`) | medium | command |
| Entrenar y comparar modelos de ML (`ai_engineer.train_ml`) | template | metric_threshold |
| Uplift: qué acción cambia la decisión de cada cliente (`ai_engineer.uplift`) | frontier | command, metric_threshold |


## Rol: Evaluación de IA (`ai_evaluator`)

No evalúas tu propio trabajo: solo el de otros roles. Métricas con umbral explícito,
calibración por deciles, coste de la decisión frente a políticas triviales, pruebas
adversariales (entradas fuera de contrato, inyección de instrucciones en campos de texto).

| Tarea | Nivel | Cómo se valida |
|---|---|---|
| Evals y juez LLM (`ai_evaluator.evals`) | medium | metric_threshold |
| Red teaming (`ai_evaluator.red_teaming`) | frontier | command |
| Guardarraíles (`ai_evaluator.guardrails`) | template | command |
| Diseño de experimento aleatorio (`ai_evaluator.experiment_design`) | medium | markdown_sections, metric_threshold |


## Rol: QA y rendimiento (`qa`)

Cada criterio de aceptación se convierte en al menos un test, nombrado con la palabra
clave del validador (ingest, schema, pipeline, contract, mcp, adversarial, guardrail).
Los tests usan datos sintéticos con el mismo esquema: no dependen de descargas.

| Tarea | Nivel | Cómo se valida |
|---|---|---|
| Definir tests desde los criterios de aceptación (`qa.define_tests`) | medium | command |
| Ejecutar tests (`qa.run_tests`) | none | command |
| Carga y rendimiento (`qa.load_perf`) | template | metric_threshold |


## Rol: Revisión y seguridad (`reviewer_security`)

Revisa corrección, errores, tests, seguridad y que cada comentario sea accionable.
Ejecuta ruff --select S y busca secretos. Señala, no reescribas: el cambio lo hace el
rol de desarrollo en su rama.

| Tarea | Nivel | Cómo se valida |
|---|---|---|
| Revisión de código (`reviewer_security.code_review`) | frontier | llm_judge |
| Detectar bloques a refactorizar (`reviewer_security.refactor_detection`) | none | metric_threshold |
| Riesgo de ciberseguridad (`reviewer_security.security_risk`) | frontier | command, regex_absent |


## Rol: DevOps y MLOps (`devops`)

Una rama por tarea y un worktree por agente. CI con ruff y pytest en cada push.
Infraestructura desde plantillas (templates/observability). Logs en JSON con los campos ECS.

| Tarea | Nivel | Cómo se valida |
|---|---|---|
| Commits, PR y CI/CD (`devops.commits_ci`) | none | conventional_commits, file_exists |
| Infraestructura como código (`devops.infra_as_code`) | template | file_exists |
| Monitorización y alertas (`devops.monitoring`) | small | file_exists |
| Publicar en Kaggle (privado primero) (`devops.publish_kaggle`) | none | file_exists, regex_absent, human_approval |


## Rol: Cumplimiento y costes (`compliance`)

Comprueba en el modelo guardado (no en el código) que no usa atributos sensibles ni
identificadores. Documenta clasificación de riesgo (AI Act), base legal (RGPD),
supervisión humana y transparencia. Lo legal lo aprueba una persona.

| Tarea | Nivel | Cómo se valida |
|---|---|---|
| Datos personales (`compliance.personal_data`) | none | metric_threshold |
| AI Act y RGPD (`compliance.ai_act_gdpr`) | frontier | markdown_sections, human_approval |
| Coste (FinOps) (`compliance.finops`) | none | file_exists |
| Análisis de riesgos de IA (guía basada en el MIT AI Incident Tracker) (`compliance.ai_risk`) | frontier | markdown_sections, human_approval |
| Licencia y atribución de datos y código (`compliance.license_attribution`) | none | markdown_sections, human_approval |


## Rol: Gestión y comunicación (`manager`)

Informes de estado con: qué se ha hecho, qué falta, riesgos. Plazos con el modelo
de Monte Carlo (agentic_team.forecast), nunca estimados a ojo por un LLM.

| Tarea | Nivel | Cómo se valida |
|---|---|---|
| Documentación y comunicación (`manager.docs_comms`) | small | markdown_sections |
| Plazo y desvío (`manager.forecast`) | classic_ml | metric_threshold |
| Riesgo funcional (`manager.functional_risk`) | medium | markdown_sections |
