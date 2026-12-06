# 4. Enrutado por tamaño de modelo

## Los niveles (`config/models.yaml`)

| Nivel | Qué es | Ejemplos de tarea |
|---|---|---|
| `none` | Utilidades deterministas, sin modelo | ejecutar tests, comprobar dependencias, complejidad |
| `template` | Plantilla reutilizable | aplicar la plantilla de ML, ingesta, observabilidad |
| `classic_ml` | Modelo estadístico, no un LLM | previsión de plazo y desvío |
| `small` | Hasta ~14B parámetros, local con Ollama | código rutinario, documentación, alertas |
| `medium` | 30-70B o modelo comercial intermedio | definir tests, contratos de API, evals |
| `frontier` | Modelo comercial de gama alta | definición, ADR, código complejo, seguridad |
| `human` | Una persona | último escalón |

Los tamaños son orientativos. Lo que importa es el orden: empezar por lo más
barato que pueda hacer bien la tarea.

## Proveedores con respaldo

Cada nivel tiene una lista de proveedores. `LLMRouter` (`src/agentic_team/llm.py`)
usa el primero disponible: para `small`, Ollama en `localhost:11434` y, si no
responde, Claude Haiku por API. Así el mismo código corre en tu portátil y en CI.

Ollama expone una API HTTP local (`/api/chat`). Para probarlo:

```bash
ollama pull qwen2.5-coder:7b
ollama serve
```

## Cómo decide el enrutador (`src/agentic_team/router.py`)

1. Parte del nivel por defecto de la tarea en `config/roles.yaml`.
2. Aplica señales de `config/routing.yaml`:
   - riesgo `high`: sube un nivel;
   - 8 puntos o más: sube un nivel;
   - toca rutas sensibles (`auth`, `pii`, `payments`…): mínimo `frontier`.
3. Aplica **suelos** (nunca menos: la revisión de seguridad siempre en `frontier`) y
   **techos** (nunca más sin escalar: el código rutinario no pasa de `medium`).
4. Si la tarea ya falló la validación, parte del nivel al que se escaló.

Cada decisión guarda sus **motivos**. Se ven con `agentic plan --why` y quedan en la
traza: si una tarea fue al modelo caro, se puede auditar por qué.

## Escalado

Si la validación falla, se reintenta en el mismo nivel (`retries.per_tier`). Si
vuelve a fallar, sube un peldaño: `small → medium → frontier → human`. Tras
`max_escalations`, la tarea pasa a una persona. Una utilidad o plantilla que falla
no se "arregla" con un modelo más grande sin más: la revisa un modelo pequeño o una persona.

## Pruébalo

```bash
agentic plan examples/churn/backlog.yaml --why | grep -A4 T21
python -m pytest tests/test_router.py -v
```
