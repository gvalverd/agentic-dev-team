# 13. Plazo y desvío con Monte Carlo

## Por qué no un LLM

La pregunta "¿cuándo terminamos?" es numérica y hay datos (la velocidad histórica).
Un LLM daría una cifra no reproducible y sin incertidumbre. Un modelo estadístico
clásico da una distribución.

## Cómo funciona (`src/agentic_team/forecast.py`)

1. Se suman los puntos pendientes del backlog (55 en el caso).
2. Se toma la historia de puntos cerrados por día (`examples/churn/history.yaml`,
   **datos de ejemplo**).
3. Cada simulación sortea días de la historia, con reemplazo, hasta completar los puntos.
4. Tras 10.000 simulaciones se leen los percentiles: P50, P80, P95.

Resultado con los datos de ejemplo: P50 15 días, P80 16, P95 18. Frente a un plan
de 10 días, la probabilidad de llegar a tiempo es menor del 1 % y el desvío a P80 es
de 6 días. Esa es la conversación útil con negocio: no "acabaremos el día X", sino
"con un 80 % de confianza, en 16 días".

## Pruébalo

```bash
python -m agentic_team.forecast --backlog examples/churn/backlog.yaml \
  --history examples/churn/history.yaml --planned-days 15 --out /tmp/f.json
```

Sustituye `history.yaml` por los puntos cerrados por día de tu Jira.
