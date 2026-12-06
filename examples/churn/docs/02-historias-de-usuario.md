# Historias de usuario

> Generadas por el agente de producto (nivel frontier) desde el documento funcional.
> Validación: secciones obligatorias, juez LLM con la rúbrica INVEST
> (`config/rubrics/historias_invest.yaml`) y aprobación humana.
> La versión estructurada está en `../backlog.yaml`.

## HU-00 Definición del proyecto (3 puntos)

Como responsable de negocio, quiero un proyecto definido y aprobado, para que el equipo trabaje sobre lo acordado.

- Dado el brief, cuando el agente de producto genera el documento funcional, entonces tiene todas las secciones obligatorias.
- Dado el documento funcional, cuando una persona lo revisa, entonces su aprobación queda registrada antes de crear tareas en Jira.

## HU-01 Datos fiables (5 puntos)

Como analista de retención, quiero los datos de clientes validados y limpios, para confiar en lo que diga el modelo.

- Dado el CSV de origen, cuando se ejecuta la ingesta, entonces se cargan 7.043 filas con las 21 columnas del contrato y ningún identificador duplicado.
- Dado `TotalCharges` con blancos, cuando se limpia, entonces no queda ningún nulo y el informe dice cuántos valores se corrigieron.

## HU-02 Modelo de riesgo de baja (8 puntos)

Como responsable de retención, quiero una probabilidad de baja por cliente, para priorizar a quién llamar.

- Dado el conjunto de entrenamiento, cuando se valida con validación cruzada estratificada de 5 particiones, entonces la ROC-AUC media es al menos 0,80 y supera al modelo trivial en al menos 0,25.
- Dado el conjunto de test, cuando se agrupa por deciles de probabilidad, entonces la diferencia entre probabilidad media y tasa real de baja no supera 0,10 en ningún decil.

## HU-03 Decisión de contacto (5 puntos)

Como responsable de retención, quiero una regla de contacto basada en coste, para gastar el presupuesto donde rinde.

- Dados los supuestos de coste y valor, cuando se aplica la regla al conjunto de test, entonces el coste esperado es menor que llamar a todos y que no llamar a nadie.

## HU-04 Servicio para CRM y asistentes (5 puntos)

Como equipo de CRM, quiero una API y una herramienta MCP de puntuación, para integrarla en nuestros sistemas y asistentes.

- Dado un cliente válido, cuando se llama a `/predict`, entonces se devuelve una probabilidad entre 0 y 1, la decisión y el ahorro esperado.
- Dado un cliente con un valor fuera de contrato o un campo desconocido, cuando se llama a `/predict`, entonces se responde 422 sin puntuar.
- Dado el servicio en local, cuando se lanzan 300 peticiones, entonces el p95 de latencia es menor de 200 ms.

## HU-05 Cumplimiento y operación (3 puntos)

Como delegado de protección de datos, quiero que el modelo no use atributos sensibles y que el proyecto esté documentado y trazado, para cumplir RGPD y AI Act.

- Dado el modelo guardado, cuando se inspeccionan sus variables, entonces no incluye género, identificadores ni la variable objetivo.
- Dado el repositorio, cuando se ejecuta la CI, entonces pasan ruff (incluidas reglas de seguridad) y los tests, y no hay secretos.
