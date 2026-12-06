# Revisión de código: servicio de puntuación (API y MCP)

> Rol: revisión y seguridad (nivel frontier). Validación: juez LLM con la rúbrica
> `config/rubrics/revision_codigo.yaml`. Revisa y señala; los cambios los hace desarrollo.

## Corrección

- `service.score` calcula la decisión con la misma regla que `decision.should_contact`:
  correcto, no hay dos implementaciones.
- `expected_saving_eur` puede ser negativo cuando no compensa contactar. Es correcto,
  pero conviene documentarlo en el contrato de salida. **Cambio propuesto:** añadir
  `description` al campo en `schema.Prediction`.

## Errores y casos límite

- Sin modelo entrenado, `/predict` responde 503 y `/health` dice `sin_modelo`: bien.
- `load_model` usa `lru_cache`: si se reentrena con el servicio arrancado, sigue
  sirviendo el modelo anterior. **Cambio propuesto:** endpoint de recarga o versión
  de modelo en la ruta del fichero.

## Tests

- Contrato, rangos, campos desconocidos, inyección en texto y extremos cubiertos
  (`tests/test_api.py`). Falta un test de concurrencia. **Cambio propuesto:** añadirlo
  en la tarea de rendimiento.

## Seguridad

- Entrada cerrada con `extra="forbid"` y `Literal`: no entra texto libre al modelo.
- La descarga de datos solo acepta HTTPS y la URL viene de configuración.
- `ruff --select S` sin hallazgos; sin secretos en el repositorio.
- La API no tiene autenticación. **Cambio propuesto:** antes de exponerla fuera de
  local, añadir autenticación en la pasarela o en FastAPI.

## Resumen accionable

1. Documentar `expected_saving_eur` en el contrato.
2. Recarga de modelo o versionado en la ruta.
3. Test de concurrencia.
4. Autenticación antes de salir de local.
