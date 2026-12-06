# agentic-dev-team

**Un equipo de desarrollo de software completo, orquestado con agentes.** Cada tarea va
al nivel de modelo que necesita, o a ninguno cuando basta una plantilla o una
utilidad, y nada se da por terminado sin pasar su validación.

![Diagrama del equipo](docs/diagrama-equipo.png)

## La idea

No se programa con IA desde el chat. Se programa con un proceso:

1. **Definición.** Un agente de producto con un modelo grande convierte la petición
   de negocio en documento funcional, historias con criterios de aceptación y
   backlog. Una persona lo aprueba antes de que pase a Jira.
2. **Orquestación.** El orquestador ordena el backlog en oleadas paralelas y el
   enrutador decide el nivel de cada tarea: sin IA, plantilla, ML clásico, modelo
   pequeño o local, mediano, frontier o una persona. Deja escrito el porqué.
3. **Roles.** Doce roles de un equipo real: diseño, arquitectura de software y de
   datos, ingeniería de datos, desarrollo, ingeniería y evaluación de IA, QA,
   revisión y seguridad, DevOps, cumplimiento y gestión.
4. **Validación.** Cada tarea tiene validadores explícitos: tests, umbrales de
   métricas, reglas de seguridad, formato de commits, juez LLM con rúbrica cerrada
   y aprobación humana. Si falla, se reintenta, se sube de modelo o se escala a una persona.
5. **Memoria y observabilidad.** La memoria vive en Git, el backlog y la
   documentación, no en el chat. Todo queda en logs JSON listos para Elastic y Grafana.

Funciona sobre **Claude Code** (subagentes, hooks y comandos), con adaptadores
generados para **Codex** (`AGENTS.md`) y **Cursor** (reglas).

## El caso: predecir no es decidir

[`examples/churn`](examples/churn/README.md) resuelve el caso clásico de *Telco
Customer Churn* con esta estructura: de una petición de tres frases a un modelo
validado, una API REST, una herramienta MCP, una política de acciones por cliente y
un notebook para Kaggle. 38 tareas.

La ROC-AUC (0,84) es la de casi todos los trabajos con estos datos: con ellos, ordenar
bien a los clientes ya no diferencia. Lo que este caso añade es lo que casi nadie hace:

1. **De la probabilidad a la decisión.** A quién llamar según el coste del contacto y el
   valor de cada cliente, comparado con llamar a todos y con no llamar a nadie.
2. **Cuándo compensa el modelo.** Un análisis de sensibilidad muestra que con contactos
   baratos casi da igual llamar a todos (ahorro ≈ 1 %) y que con contactos caros el
   modelo ahorra hasta un 11-15 % [supuestos hipotéticos].
3. **Validar sin engañarse.** Test apartado, validación cruzada estratificada, modelo
   trivial de referencia y calibración por deciles (desviación máxima 0,076).
4. **Cumplimiento comprobado.** El género queda fuera y se verifica en el modelo
   guardado, no en el código.
5. **Qué acción para qué cliente.** No basta con saber quién se va: hay clientes que se
   quedan igual, que se van igual, que se quedan si actúas y que se van *porque*
   actúas. Con un experimento aleatorio **simulado** (y marcado como tal) se muestra
   que ofrecer a los de más riesgo pierde dinero y que elegir por efecto lo gana, sin
   tocar precios: ofertas, atención prioritaria o llamadas de cuidado.
6. **Construido por un equipo de agentes.** Cada paso con su rol, su nivel de modelo y
   su validación, y el notebook de Kaggle generado desde el código y comprobado para
   que reproduzca exactamente las mismas métricas.

| Resultado (datos reales, test apartado) | Valor |
|---|---|
| ROC-AUC en validación cruzada (5 particiones) | 0,846 ± 0,013 |
| ROC-AUC en test | 0,842 |
| Diferencia máxima de calibración por decil | 0,076 |
| Ahorro frente a la mejor política trivial, contacto a 10 € / a 80 € | 1,2 % / 10,9 % [supuestos hipotéticos] |
| Latencia p95 de `/predict` (en proceso) | 6 ms |
| Atributos sensibles en el modelo | 0 |
| Acciones por cliente, valor frente a no hacer nada: ofrecer a los de más riesgo / política de uplift [simulado] | −20.974 € / +2.724 € |
| Perros dormidos contactados: ofrecer a los de más riesgo / política de uplift [simulado] | 308 / 0 |

## Aprende la tecnología

[`docs/aprende`](docs/aprende/00-indice.md): 14 capítulos que explican cada pieza
paso a paso, con algo para ejecutar al final de cada uno.

## Empezar

```bash
pip install -e ".[dev]"
agentic catalog                                    # roles, tareas, niveles y validadores
agentic plan examples/churn/backlog.yaml --why     # oleadas y motivos del enrutado
agentic explain examples/churn/backlog.yaml        # cómo se valida cada tarea

pip install -e "examples/churn/project[dev]"
python -m churn.data && python -m churn.quality && python -m churn.train
agentic run examples/churn/backlog.yaml --mode validate \
  --approvals examples/churn/approvals.yaml --log runs/local.jsonl
agentic report runs/local.jsonl
```

Modos del orquestador:

| Modo | Qué hace |
|---|---|
| `plan` | Solo enruta; no ejecuta ni valida |
| `validate` | Valida los artefactos que ya existen (hechos por agentes o personas) |
| `live` | Ejecuta (utilidades, plantillas, LLM por API u Ollama, Claude Code o Codex sin interfaz) y valida, con reintentos y escalado |

## Estructura

```
config/            niveles de modelo, roles y tareas con su validación, reglas de enrutado, rúbricas
src/agentic_team/  orquestador, enrutador, clientes de modelos, ejecutores, validadores, telemetría, CLI
templates/         plantillas: ml_tabular (extraída del caso) y observability
adapters/          Claude Code, Codex y Cursor, generados desde config/
.claude/           el adaptador de Claude Code aplicado a este repositorio
examples/churn/    el caso completo: brief, documentos, backlog, proyecto
docs/aprende/      la guía paso a paso
```

## Qué es real y qué no

- El código, los tests (56), las métricas y los informes se han ejecutado de verdad.
- Los documentos de definición y revisión los escribió Claude actuando como cada rol
  en una sesión de trabajo. El orquestador valida esos artefactos en modo `validate`.
  El modo `live` con modelos está implementado pero aquí no se ha ejecutado contra
  APIs ni Ollama.
- Los supuestos económicos del caso y la velocidad histórica del equipo son
  **hipotéticos** y están marcados como tales.
- La parte de acciones por cliente usa un **experimento simulado** con efectos
  inventados: enseña el método y sus trampas, no dice cómo responden clientes reales.
- El `docker-compose` de observabilidad no se ha probado en este entorno.
- Las aprobaciones humanas están **pendientes** a propósito.

## Licencia

MIT. El dataset *Telco Customer Churn* no se incluye: se descarga de
[IBM/telco-customer-churn-on-icp4d](https://github.com/IBM/telco-customer-churn-on-icp4d)
(Apache 2.0).
