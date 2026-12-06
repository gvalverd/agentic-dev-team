# Informe de ejecución

| Nivel | Tareas | Pasan | Pendientes | Fallan |
|---|---|---|---|---|
| none | 6 | 6 | 0 | 0 |
| template | 6 | 6 | 0 | 0 |
| classic_ml | 1 | 1 | 0 | 0 |
| small | 2 | 2 | 0 | 0 |
| medium | 6 | 6 | 0 | 0 |
| frontier | 9 | 4 | 5 | 0 |

Tareas validadas: 30. Sin llamar a ningún LLM: 13 (43 %).
Tokens registrados en esta traza: 0.

Notas:

- Generado con `agentic report runs/churn-validate.jsonl`. La traza completa está en
  [`../traza-validacion.jsonl`](../traza-validacion.jsonl), un evento JSON por línea,
  lista para cargar en Elastic.
- 0 tokens porque es una ejecución en modo `validate`: valida artefactos ya hechos y
  no llama a modelos. En modo `live` aquí aparecerían tokens y coste por nivel.
- Las 5 tareas pendientes son de nivel frontier: 3 esperan aprobación humana y
  3 esperan al juez LLM (T02 espera las dos cosas).
