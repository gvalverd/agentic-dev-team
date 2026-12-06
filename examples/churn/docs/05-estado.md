# Estado del proyecto churn

> Rol: gestión (nivel small). Escrito a partir de la traza de validación
> (`agentic report`). Validación: secciones obligatorias.

## Qué se ha hecho

- 30 tareas en 13 oleadas y 18 ramas, fusionadas por orden de oleada.
- 25 tareas validadas y 5 pendientes de aprobación humana o del juez LLM.
- 13 de las 30 tareas (43 %) se han resuelto sin llamar a ningún LLM: utilidades,
  plantillas y un modelo estadístico clásico.
- Modelo: regresión logística, ROC-AUC 0,846 ± 0,013 en validación cruzada y 0,842
  en test; calibración con una diferencia máxima de 0,076 por decil.
- Decisión de contacto: ahorro de unos 2.940 € frente a la mejor política trivial en
  el conjunto de test, con supuestos económicos **hipotéticos**.
- API REST y herramienta MCP con el mismo contrato; p95 de 6 ms en proceso.
- Ningún atributo sensible en el modelo guardado; sin hallazgos de seguridad en ruff
  ni secretos en el repositorio.

## Qué falta

- Aprobación humana del documento funcional (T01), de las historias (T02) y del
  análisis de cumplimiento (T24).
- Ejecutar el juez LLM sobre historias (T02), ADR (T07) y revisión de código (T22).
- Validar los supuestos económicos con negocio y repetir la decisión.
- Aplicar los cuatro cambios propuestos en la revisión de código.
- Probar el `docker-compose` de observabilidad.

## Riesgos

- Con los supuestos actuales la política contacta al 72 % de los clientes: el modelo
  aporta poco frente a llamar a todos. Hay que fijar los costes reales.
- Plazo: con la velocidad de ejemplo, el P80 es de 16 días frente a 10 planificados
  (desvío de 6 días). Sustituir por la velocidad real del equipo.
- Datos sin fechas: el rendimiento en clientes futuros puede ser menor.
