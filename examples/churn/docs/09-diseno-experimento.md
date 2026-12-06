# Diseño del experimento de acciones de retención

> Rol: evaluación de IA (nivel medium). Validación: secciones obligatorias y tamaño de
> muestra calculado en `project/reports/uplift.json`. Es el experimento que haría
> falta en la realidad para sustituir la simulación.

## Hipótesis

Alguna de las tres acciones reduce la baja mensual en al menos 3 puntos en algún grupo
de clientes, y en otros grupos no sirve o empeora (perros dormidos).

## Brazos

| Brazo | Acción | Coste supuesto |
|---|---|---|
| Control | Servicio estándar | 0 € |
| A | Oferta de retención (bono o mejora de servicio, **sin tocar la tarifa**) | 10 € |
| B | Atención prioritaria: se le atiende antes cuando llama | 1 € |
| C | Llamada de cuidado de un agente senior | 5 € |

Ningún brazo empeora el servicio estándar: todos añaden algo.

## Asignación aleatoria

Cada cliente se asigna por sorteo: 25 % a control y 25 % a cada acción. Sin sorteo,
el equipo contactaría a quien cree que se va y el efecto de la acción se mezclaría
con esa selección: no se podría saber si la acción funciona o si esos clientes
habrían respondido igual. El sorteo se estratifica por decil de riesgo para que todos
los brazos tengan la misma mezcla de clientes.

## Tamaño de muestra

Prueba de dos proporciones, bilateral, con tasa base del 26,5 %, efecto mínimo de
3 puntos, α = 0,05 y potencia del 80 %:

    n = (z₀,₉₇₅ + z₀,₈₀)² · (p₁(1−p₁) + p₂(1−p₂)) / (p₁ − p₂)²  ≈  3.270 clientes por brazo

Con 4 brazos hacen falta unos **13.080** clientes-campaña: con una cartera de 7.043
clientes, **dos campañas mensuales**. Para efectos por segmento hacen falta más.

## Métrica principal

Tasa de baja a 30 días por brazo. Secundarias: valor esperado neto (LTV recuperado
menos coste) y quejas o contactos negativos (para detectar perros dormidos).

## Grupo de control permanente

Un 5 % de clientes que nunca recibe acciones, durante todo el año, para medir el
efecto acumulado y detectar si el efecto de las acciones se desgasta.

## Análisis

1. Efecto medio por brazo con su intervalo de confianza.
2. Efecto por segmento (riesgo × contrato × soporte técnico × antigüedad), contraído
   hacia cero cuando hay pocos datos.
3. Política: acción con mayor valor neto por cliente; se evalúa con IPS sobre una
   campaña **distinta** de la usada para aprender, para no ser optimistas.

## Ética

- Nadie queda por debajo del servicio estándar.
- No se usan género ni identificadores; `SeniorCitizen` se vigila: se compara la
  proporción de acciones extra entre mayores y no mayores.
- Se informa de las condiciones de las ofertas igual a todos los que las reciben.
