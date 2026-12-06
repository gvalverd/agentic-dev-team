# 12. Cumplimiento: atributos sensibles, AI Act y RGPD

## Comprobar el modelo, no el código

`churn.compliance` abre el **modelo guardado** y lee las variables con las que se
entrenó (`feature_names_in_`). Compara con la lista prohibida: identificador,
variable objetivo y atributos sensibles de `project.yaml`. El resultado va a
`reports/compliance.json` y el validador exige `sensitive_features_in_model == 0`.

Mirar el código no basta: alguien puede cambiar la lista de variables en otro
sitio. El modelo guardado es lo que de verdad decide.

## Lo que no se puede automatizar

`docs/04-cumplimiento.md` prepara la clasificación de riesgo según el AI Act, la
base legal, los datos sensibles, la supervisión humana y la transparencia. Tiene
secciones obligatorias y **aprobación humana**: ningún agente firma por el
responsable legal.

Puntos abiertos en el caso:

- `SeniorCitizen` es un indicador de edad. Se usa, pero queda marcado para revisión.
- La decisión es una recomendación: la toma una persona (art. 22 del RGPD).
