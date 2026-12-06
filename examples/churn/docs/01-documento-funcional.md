# Documento funcional: riesgo de baja y decisión de contacto

> Generado por el agente de producto (nivel frontier) a partir de `00-brief.md`.
> Estado: **pendiente de aprobación** (ver `approvals.yaml`). Las cifras económicas
> son supuestos marcados como tales.

## Objetivo

Reducir el coste de las bajas de clientes decidiendo a quién contactar con una
oferta de retención. Métrica de éxito principal: **coste esperado de la política de
contacto** (contactos + ingresos perdidos) menor que el de las dos políticas
triviales: llamar a todos o no llamar a nadie.

## Alcance

Dentro:
- Puntuación de probabilidad de baja por cliente.
- Regla de decisión de contacto basada en coste y valor del cliente.
- API REST para el CRM y herramienta MCP para asistentes internos.
- Informe de calidad de datos, métricas, cumplimiento y rendimiento.

Fuera (explícitamente):
- Diseño de la oferta de retención y su precio.
- Integración real con el CRM (se entrega el contrato de API, no el conector).
- Reentrenamiento automático y monitorización de deriva en producción.
- Explicaciones individuales por cliente (siguiente versión).

## Usuarios

| Usuario | Para qué decisión | Cómo lo usa |
|---|---|---|
| Responsable de retención | A quién llamar esta semana | Lista ordenada desde el CRM |
| Equipo de CRM | Integrar la puntuación | API `/predict` |
| Asistentes internos (agentes) | Responder "¿llamo a este cliente?" | Herramienta MCP `predict_churn_risk` |
| Delegado de protección de datos | Aprobar el uso | Informe de cumplimiento |

## Requisitos funcionales

1. RF-1 Cargar el fichero de clientes y rechazarlo si no cumple el esquema.
2. RF-2 Limpiar los valores no numéricos de importes y registrar cuántos se corrigen.
3. RF-3 Estimar la probabilidad de baja de cada cliente.
4. RF-4 Decidir si se contacta: contactar si `p · tasa_éxito · valor_cliente > coste_contacto`.
5. RF-5 Exponer la puntuación y la decisión por API y por MCP con el mismo contrato.
6. RF-6 Rechazar entradas fuera de contrato (valores, rangos, campos desconocidos).

## Requisitos no funcionales

- RNF-1 Latencia p95 de `/predict` por debajo de 200 ms en local.
- RNF-2 Reproducible: semillas fijas, configuración en `project.yaml`.
- RNF-3 Tests sin dependencia de descargas (datos sintéticos con el mismo esquema).
- RNF-4 Sin secretos en el repositorio; análisis de seguridad en CI.

## Datos

- Fuente: *Telco Customer Churn* (IBM, publicado en el repositorio
  `IBM/telco-customer-churn-on-icp4d`, licencia Apache 2.0; también en Kaggle).
- 7.043 filas, 21 columnas; variable objetivo `Churn` (Yes/No), 26,5 % de bajas.
- Limitación conocida: `TotalCharges` llega como texto con 11 valores en blanco
  (clientes con antigüedad 0).
- Es una foto fija sin fechas: no permite validar con cortes temporales. En un caso
  real habría que separar entrenamiento y prueba por fecha.

## Riesgos

| Riesgo | Mitigación |
|---|---|
| El modelo usa atributos sensibles (género) | Excluidos por configuración y comprobados en el modelo guardado |
| Supuestos económicos erróneos | Parámetros en `project.yaml`, a validar con negocio antes de usar |
| Probabilidades mal calibradas llevan a malas decisiones | Validación de calibración por deciles con umbral |
| Entradas manipuladas a través del asistente | Contrato cerrado: valores permitidos y campos extra rechazados |
| Sobreajuste a esta muestra | Validación cruzada estratificada y conjunto de test apartado |

## Métricas de éxito

| Métrica | Umbral | Dónde se comprueba |
|---|---|---|
| ROC-AUC media en validación cruzada | ≥ 0,80 | `reports/metrics.json` |
| Mejora frente al modelo trivial | ≥ 0,25 de ROC-AUC | `reports/metrics.json` |
| Diferencia máxima de calibración por decil | ≤ 0,10 | `reports/metrics.json` |
| Ahorro frente a la mejor política trivial | > 0 € | `reports/metrics.json` |
| Latencia p95 | ≤ 200 ms | `reports/perf.json` |
| Atributos sensibles en el modelo | 0 | `reports/compliance.json` |

Supuestos económicos [supuesto]: coste por contacto 10 €, éxito de la retención 30 %,
valor del cliente = 12 meses de su cuota mensual.
