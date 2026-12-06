# Cumplimiento: RGPD y AI Act

> Rol: cumplimiento (nivel frontier). Requiere aprobación humana: esto no es
> asesoramiento legal, es la preparación para que lo revise quien tiene que firmarlo.

## Clasificación de riesgo

Puntuación de clientes para acciones comerciales de retención. Según el análisis
del agente, no encaja en los usos de alto riesgo del anexo III del AI Act (no es
solvencia, seguros de vida o salud, empleo ni servicios esenciales). [Pendiente de
confirmar por el responsable legal.]

## Base legal

Interés legítimo para la retención de clientes propios, con prueba de ponderación.
Los clientes deben poder oponerse a este tratamiento.

## Datos sensibles

- Excluido del modelo: `gender`. Comprobado en el modelo guardado
  (`reports/compliance.json`, `sensitive_features_in_model = 0`).
- A revisar: `SeniorCitizen` (indicador de edad). Riesgo de trato diferente por edad.

## Supervisión humana

El sistema recomienda a quién contactar; la decisión y la oferta las toma el equipo
de retención. No hay decisiones automatizadas con efectos jurídicos (art. 22 RGPD).

## Transparencia

- Documentación del modelo: `project/reports/metrics.json` y este documento.
- La API devuelve la versión del modelo en cada respuesta.
