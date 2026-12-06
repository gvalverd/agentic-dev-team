# Análisis de riesgos de IA: acciones de retención por cliente

> Rol: cumplimiento (nivel frontier). Sigue la guía de Gabriel basada en la escala de
> gravedad del MIT AI Incident Tracker (adaptación propia, no metodología oficial del
> MIT ni análisis jurídico). Gravedades y probabilidades son **propuestas para
> revisar**: no se han contrastado con los umbrales oficiales vigentes. Requiere
> aprobación humana.

## Delimitación del sistema

- **Propósito:** decidir qué acción añadir a cada cliente (ninguna, oferta, atención
  prioritaria, llamada de cuidado) para reducir bajas con el menor coste.
- **Usuarios:** equipo de retención y centro de atención.
- **Afectados:** clientes, en especial los que no reciben acciones extra.
- **Datos:** contrato, servicios, cuota, antigüedad, `SeniorCitizen`. Sin género ni identificadores en el modelo.
- **Autonomía:** recomienda; las personas ejecutan. No cambia precios ni baja el servicio estándar.

## Escenarios

| ID | Causa → fallo → exposición → daño |
|---|---|
| R1 | El modelo usa `SeniorCitizen` o variables relacionadas → los mayores reciben menos acciones extra → trato peor por edad |
| R2 | Se decide con la simulación como si fueran datos reales → acciones mal elegidas → pérdida económica y decisiones sin base |
| R3 | Se contacta a perros dormidos → bajas provocadas → pérdida económica y molestia al cliente |
| R4 | Las ofertas solo llegan a algunos clientes sin criterio explicable → percepción de trato injusto |
| R5 | Datos de contacto y uso usados para perfilar sin base legal clara → problema de privacidad |

## Fichas de riesgo

| ID | Categorías MIT | Gravedad inherente | Probabilidad / exposición | Controles existentes (evidencia) | Medidas propuestas | Riesgo residual | Validación |
|---|---|---|---|---|---|---|---|
| R1 | Trato diferencial; derechos humanos y civiles | Menor a sustancial (sin determinar) | Desconocida; exposición: toda la cartera | Proporción de acciones extra por `SeniorCitizen` en `uplift.json` (0,563 frente a 0,536) | Umbral de alerta si la proporción de un grupo baja del 80 % de la del otro; revisión trimestral | Menor, si el control funciona | Indicador en cada campaña; responsable: cumplimiento |
| R2 | Pérdidas económicas; epistémico | Sustancial | Alta si nadie lee los avisos | Avisos de "SIMULADO" en código, informe y notebook | Bloquear despliegue hasta tener el experimento real (`09-diseno-experimento.md`) | Menor | Aprobación humana antes de usar la política |
| R3 | Pérdidas económicas; psicológico | Menor | Desconocida | La política no contacta a perros dormidos en la simulación (0 contactados) | Medir quejas y bajas por brazo en el experimento real | Menor | Métrica secundaria del experimento |
| R4 | Trato diferencial | Menor | Media | Criterio documentado (valor esperado) y sin cambios de tarifa | Condiciones de las ofertas públicas e iguales para quien las recibe | Insignificante a menor | Revisión de comunicaciones |
| R5 | Privacidad | Menor a sustancial (sin determinar) | Desconocida | Sin datos de contacto en el modelo; base legal propuesta en `04-cumplimiento.md` | Prueba de ponderación del interés legítimo; derecho de oposición | Sin determinar | Revisión del delegado de protección de datos |

Categorías revisadas y descartadas, con motivo: físico, infraestructuras, daños
materiales, medioambiental, contenido tóxico, normas democráticas y explotación
sexual infantil no tienen un escenario plausible en este sistema.

## Riesgos de ejecución

No son categorías del MIT y van aparte: supuestos económicos sin validar, cartera
pequeña para efectos por segmento (hacen falta varias campañas) y efecto de las
acciones que puede desgastarse con el tiempo.

## Plan de validación

1. Experimento real antes de cualquier uso de la política.
2. Indicador de trato diferencial por `SeniorCitizen` en cada campaña.
3. Evaluación de la política con IPS en una campaña no usada para aprender.
4. Aprobación de cumplimiento y del delegado de protección de datos.

## Limitaciones

Las categorías se solapan; la gravedad y la probabilidad aquí son propuestas sin
contrastar con los umbrales oficiales; los recuentos del tracker no son
probabilidades. Este análisis no sustituye a una revisión jurídica.
