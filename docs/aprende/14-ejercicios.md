# 14. Ejercicios

1. **Tu primera ejecución.** Instala, ejecuta `agentic plan --why` y explica con tus
   palabras por qué T21 va a `frontier` y T27 a `small`.
2. **Aprobar.** Aprueba T01, T02 y T24 en `approvals.yaml` y vuelve a validar.
   ¿Qué tareas siguen pendientes y por qué?
3. **Romper una métrica.** Sube el umbral de ROC-AUC de T11 a 0,90. Ejecuta en modo
   `validate`. Bájalo de nuevo.
4. **Modelo local.** Instala Ollama con `qwen2.5-coder:7b`, ejecuta una tarea `llm`
   en modo `live` (por ejemplo T30) y mira en la traza qué proveedor la hizo.
5. **Juez LLM real.** Con `ANTHROPIC_API_KEY` definida, ejecuta T02 en modo `live`.
   Lee los motivos del juez en la traza: ¿son razonables?
6. **Nueva regla de enrutado.** Añade a `routing.yaml` que las tareas que tocan
   `api.py` tengan mínimo `medium`. Escribe el test en `tests/test_router.py`.
7. **Nuevo validador.** Crea `json_schema` (valida un JSON contra un esquema) en
   `validators/core.py`, regístralo con `@register` y úsalo en una tarea.
8. **Otro caso con la misma plantilla.** Aplica `ml_tabular` a otro dataset tabular:
   cambia `project.yaml`, adapta `schema.py` y repite el backlog.
9. **Paralelo de verdad.** Crea los worktrees de la oleada 9 y lanza dos subagentes
   de Claude Code a la vez, uno en cada carpeta.
10. **Observabilidad.** Levanta el `docker-compose`, carga una traza y construye en
    Grafana un panel de "porcentaje de tareas sin LLM".
