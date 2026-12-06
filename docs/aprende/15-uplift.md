# 15. Qué acción para qué cliente: LTV, uplift y experimentos

Código: `examples/churn/project/src/churn/ltv.py` y `uplift.py`.
Resultados: `reports/uplift.json`. **La parte de efectos es una simulación.**

## 1. Quién falta en los datos y por qué importa

`Churn = Yes` son los clientes que se fueron **el último mes**. Los que se fueron
antes no están: el fichero es una foto de quienes eran clientes al empezar ese mes.
Para predecir la baja del mes siguiente no importa. Para calcular cuánto dura un
cliente sí: la antigüedad solo la vemos en los que sobrevivieron (sesgo de
supervivencia). Por eso el LTV sale de la probabilidad **mensual** del modelo.

## 2. LTV

```
LTV = cuota · margen · Σ_{t=1..36} ((1 − p) / (1 + d))^t
```

Margen 50 % y descuento 1 % mensual son supuestos. En este dataset la baja mensual
es altísima (26,5 %), así que el cliente medio vale unos 227 €: las acciones tienen
que ser baratas.

## 3. Los cuatro tipos de cliente

| Tipo | Si actúas | Qué hacer |
|---|---|---|
| Seguro | Se queda igual | Nada |
| Perdido | Se va igual | Nada |
| Persuadible | Se queda | Actuar |
| Perro dormido | Se va porque le contactas | No tocar |

La probabilidad de baja no distingue al persuadible del perdido. Hace falta el
**efecto** de la acción.

## 4. Por qué el experimento tiene que ser aleatorio

Si el equipo elige a quién llamar, llama a los que cree que se van; el efecto de la
llamada se mezcla con esa elección (sesgo de selección). Con sorteo, los grupos son
comparables y la diferencia de bajas entre ellos es el efecto. Diseño completo, con
tamaño de muestra (≈ 3.270 clientes por brazo): `examples/churn/docs/09-diseno-experimento.md`.

## 5. La simulación

Seis campañas con asignación aleatoria (25 % control, 25 % cada acción) y una
"verdad" inventada que decide el tipo de cada cliente y el efecto de cada acción.
Sirve para comprobar si el método recupera lo que sabemos que es verdad.

## 6. Dos formas de estimar el efecto

- **T-learner:** un modelo de baja por acción; efecto = baja con acción − baja sin
  acción. Flexible, pero ruidoso con pocos datos por grupo.
- **Segmentos con contracción:** efecto medio por segmento de negocio (riesgo ×
  contrato × soporte técnico × antigüedad), encogido hacia cero con `n / (n + k)`
  cuando hay pocos datos. Pocos parámetros, estables.

Ojo: los segmentos usan variables que coinciden en parte con las reglas de la verdad
simulada. Eso favorece a este método en la simulación; en la realidad, los segmentos
son hipótesis de negocio que el experimento confirma o no.

## 7. Elegir sin mirar la verdad: IPS y margen de seguridad

Con efectos estimados con ruido, las acciones que parecen mejores lo parecen en parte
por el ruido (maldición del ganador). Dos defensas:

- **Margen de seguridad:** solo se actúa si el valor estimado supera el coste más un margen.
- **IPS** (ponderación por la probabilidad inversa): estima el valor de cualquier
  política con los datos del experimento, porque las probabilidades de asignación
  son conocidas. Con IPS se eligen aprendiz y margen, sin tocar la verdad simulada.

El IPS calculado sobre los mismos datos con los que se eligió es optimista: en la
simulación estima 16.877 € y el valor verdadero es 2.724 €. En la realidad, la
política final se evalúa en una campaña distinta.

## 8. Resultado (simulado)

| Política | Valor frente a no hacer nada | Perros dormidos contactados |
|---|---|---|
| Oferta a todos | −56.243 € | 712 |
| Oferta a los de más riesgo (mismo volumen) | −20.974 € | 308 |
| Política de uplift (segmentos) | +2.724 € | 0 |
| Oráculo (con la verdad) | +6.508 € | 0 |

La lección no es la cifra, que depende de supuestos inventados, sino el patrón:
dirigirse a los de más riesgo gasta en perdidos y despierta a perros dormidos.

## 9. Riesgos

`examples/churn/docs/10-riesgos-ia.md` aplica la guía de análisis de riesgos basada en
el MIT AI Incident Tracker: trato diferencial por edad, decisiones con datos
simulados, perros dormidos, percepción de injusticia y privacidad. Nadie queda por
debajo del servicio estándar y se vigila la proporción de acciones extra entre
clientes mayores y el resto (0,563 frente a 0,536 en la simulación).
