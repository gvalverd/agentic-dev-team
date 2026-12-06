# 11. Observabilidad: logs, Elastic y Grafana

## Un evento JSON por línea

El orquestador escribe en `runs/*.jsonl` un evento por acción (`execute`,
`validate`, `escalate`) con campos al estilo **ECS** (Elastic Common Schema):
`@timestamp`, `event.action`, `labels.run_id`, y además `task.*`, `route.tier`,
`route.reasons`, `tokens.*`, `cost.eur`, `outcome` y `validations`.

Un formato estable permite contestar con una consulta:

- ¿Qué porcentaje de tareas se resolvió sin llamar a ningún LLM?
- ¿Qué tipo de tarea escala más?
- ¿Cuánto cuesta cada tarea resuelta, por nivel?

## La cadena

```
runs/*.jsonl → Filebeat → Elasticsearch → Grafana (o Kibana)
```

La plantilla `templates/observability` (aplicada en `examples/churn/project/observability`)
trae `docker-compose.yml`, `filebeat.yml`, la fuente de datos de Grafana y un panel
con cuatro gráficos: tareas por nivel, resultado de la validación, tokens por nivel
y escalados por tipo de tarea.

```bash
cd examples/churn/project/observability
RUNS_DIR=$(git rev-parse --show-toplevel)/runs docker compose up -d
# Grafana en http://localhost:3000, panel "Equipo de agentes"
```

La seguridad de Elasticsearch está desactivada y los puertos solo escuchan en
`127.0.0.1`: es para practicar en local. **Esta parte no se ha ejecutado en el
entorno donde se construyó el repositorio** (no había Docker); revisa las versiones
de las imágenes antes de usarla.

## Sin Docker

```bash
agentic report runs/churn-validate.jsonl
```

Da la misma tabla por nivel en Markdown.
