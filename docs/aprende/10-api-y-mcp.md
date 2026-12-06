# 10. Servicio: API REST y herramienta MCP

## Un contrato, una lógica, dos salidas

- `schema.py`: el contrato con **Pydantic**. Valores cerrados con `Literal`, rangos
  con `Field(ge=..., le=...)` y `extra="forbid"` para rechazar campos desconocidos.
- `service.py`: la única función de puntuación.
- `api.py` (FastAPI) y `mcp_server.py` (MCP): capas finas que la exponen.

La decisión está en `docs/adr/0001-api-y-mcp.md`.

## FastAPI

Valida la entrada con el modelo Pydantic **antes** de llamar a tu función. Si no
cumple, responde 422 sin tocar el modelo. `/health` dice si hay modelo cargado.

```bash
uvicorn churn.api:app --reload      # documentación interactiva en /docs
```

## MCP (Model Context Protocol)

Es el estándar para que un agente use herramientas externas. El servidor declara
herramientas con nombre, descripción y esquema de entrada; el agente decide cuándo
llamarlas. Aquí la herramienta es `predict_churn_risk`.

```bash
python -m churn.mcp_server                        # servidor por stdio
claude mcp add churn -- python -m churn.mcp_server   # registrarlo en Claude Code
```

Ojo con las versiones: en la versión 2 del SDK de Python, `FastMCP` pasó a llamarse
`MCPServer`. El código importa el que exista.

## Red teaming y guardarraíles

Los escribe el rol `ai_evaluator` en `tests/test_adversarial.py`:

- campos sensibles o identificadores que se cuelan en la petición → 422;
- texto de inyección de instrucciones en un campo categórico → 422;
- valores extremos dentro de rango → la probabilidad sigue entre 0 y 1.

El contrato cerrado es el primer guardarraíl: al modelo nunca le llega texto libre.

## Rendimiento

`python -m churn.perf` mide p50 y p95 de 300 peticiones en proceso. Es una
comprobación rápida, no una prueba de carga en red: para eso usarías Locust o k6.
