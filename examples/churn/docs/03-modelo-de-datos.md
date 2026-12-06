# Modelo de datos

> Rol: arquitecto de datos (nivel frontier). Validación: secciones obligatorias.

## Entidades

Una sola entidad, **Cliente**, con una fila por cliente y la marca de baja (`Churn`).
No hay fechas: es una foto fija, sin historial.

## Diccionario

| Variable | Tipo | Valores | Uso en el modelo |
|---|---|---|---|
| customerID | texto | identificador | No (identificador) |
| gender | categoría | Female, Male | **No (atributo sensible)** |
| SeniorCitizen | entero | 0, 1 | Sí |
| Partner, Dependents | categoría | Yes, No | Sí |
| tenure | entero | meses de antigüedad, 0-72 | Sí |
| PhoneService | categoría | Yes, No | Sí |
| MultipleLines | categoría | Yes, No, No phone service | Sí |
| InternetService | categoría | DSL, Fiber optic, No | Sí |
| OnlineSecurity … StreamingMovies (6) | categoría | Yes, No, No internet service | Sí |
| Contract | categoría | Month-to-month, One year, Two year | Sí |
| PaperlessBilling | categoría | Yes, No | Sí |
| PaymentMethod | categoría | 4 métodos | Sí |
| MonthlyCharges | decimal | cuota mensual | Sí, y para el valor del cliente |
| TotalCharges | texto → decimal | importe acumulado; 11 blancos → 0 | Sí |
| Churn | categoría | Yes, No | Variable objetivo |

## Datos sensibles

- `gender`: atributo protegido. Se conserva en los datos de origen pero ningún
  modelo puede usarlo (`sensitive_features` en `project.yaml`).
- `SeniorCitizen` es un indicador de edad. Se usa porque se considera necesario para
  el riesgo de baja, pero debe revisarse con el delegado de protección de datos:
  ver `04-cumplimiento.md`.
- `customerID` identifica a la persona: no entra en el modelo ni en la API.
