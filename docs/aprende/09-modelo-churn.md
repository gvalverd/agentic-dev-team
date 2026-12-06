# 9. El modelo de churn: validar bien y decidir

Código: `examples/churn/project/src/churn/`. Resultados: `reports/metrics.json`.

## Datos y limpieza

- 7.043 clientes, 21 columnas, 26,5 % de bajas.
- `TotalCharges` llega como texto con 11 blancos: son clientes con antigüedad 0 que
  aún no han pagado. Se rellenan con **0**, su valor real, no con la media. El
  número de correcciones queda en `reports/data_quality.json`.

## Qué variables no entran

`customerID` (identificador), `Churn` (es la respuesta: meterla sería fuga de
información) y `gender` (atributo sensible). Se declaran en `project.yaml` y se
comprueban en el **modelo guardado** (`churn.compliance`).

## Cómo se valida el modelo

1. **Test apartado (20 %) desde el principio**, estratificado: misma proporción de
   bajas que el total. Se usa una sola vez, al final.
2. **Validación cruzada estratificada de 5 particiones** sobre el 80 % restante para
   comparar candidatos: modelo trivial (`DummyClassifier`), regresión logística y
   gradient boosting. Se elige por ROC-AUC media.
3. **Modelo trivial como referencia**: predice siempre la tasa media (ROC-AUC 0,5).
   Hay que superarlo con margen (≥ 0,25).
4. **Estabilidad**: desviación típica entre particiones ≤ 0,03.

Resultado con los datos reales (ver `reports/metrics.json`): gana la regresión
logística, con ROC-AUC 0,846 ± 0,013 en validación cruzada y 0,842 en test,
prácticamente empatada con gradient boosting (0,846). Con datos tabulares pequeños
y relaciones casi lineales, el modelo simple basta y es más fácil de explicar.

## Métricas

| Métrica | Qué mide | Valor en test |
|---|---|---|
| ROC-AUC | Capacidad de ordenar: ¿los que se van tienen más probabilidad? | 0,842 |
| PR-AUC | Lo mismo, centrado en la clase minoritaria | 0,635 |
| Brier | Error cuadrático medio de la probabilidad (0 es perfecto) | 0,138 |
| Calibración por deciles | Si dice 30 %, ¿se va el 30 %? Diferencia máxima | 0,076 |

La calibración importa porque la decisión usa la probabilidad tal cual. Un modelo
que ordena bien pero exagera las probabilidades tomaría malas decisiones.

## De la probabilidad a la decisión

Predecir no es decidir. Contactar a un cliente cuesta 10 € [supuesto] y, si se iba a
ir, la oferta lo retiene el 30 % de las veces [supuesto]. Su valor es 12 meses de cuota.
Se le contacta si lo que se espera recuperar supera lo que cuesta:

```
p · 0,30 · valor_cliente  >  10 €
```

El umbral no es 0,5: depende del valor de cada cliente. Se evalúa en el test con
las bajas reales, contra dos políticas triviales: llamar a todos y no llamar a nadie.
Con estos supuestos la política ahorra unos 2.900 € frente a la mejor trivial
(llamar a todos) y contacta al 72 % de los clientes. Lectura honesta: con un
contacto tan barato frente al valor del cliente, casi compensa llamar a todos; el
modelo aporta más cuanto más caro es el contacto. Ver `docs/riesgo-funcional.md`.

## Cuándo compensa el modelo: análisis de sensibilidad

`decision.sensitivity` repite la decisión para varios costes de contacto y tasas de
éxito. Ahorro frente a la mejor política trivial, en porcentaje del coste total:

| Coste por contacto | Éxito 15 % | Éxito 30 % | Éxito 50 % |
|---|---|---|---|
| 5 € | 0,5 | 0,4 | 0,4 |
| 10 € | 1,4 | 1,2 | 1,0 |
| 20 € | 3,0 | 3,1 | 3,2 |
| 40 € | 5,5 | 6,5 | 6,8 |
| 80 € | 1,8 | 10,9 | 14,5 |

Lectura: con contactos baratos, llamar a todos es casi igual de bueno. El modelo vale
más cuanto más caro es el contacto, salvo que la oferta casi nunca funcione (15 % a
80 €): entonces lo razonable es no llamar a casi nadie y la diferencia vuelve a bajar.
Esta tabla es la conversación con negocio antes de desplegar.

## Tests sin datos reales

Los tests generan clientes **sintéticos** con el mismo esquema (`tests/conftest.py`):
la CI no descarga nada ni redistribuye datos de terceros. Las métricas con datos
reales se comprueban con `metric_threshold` sobre `reports/metrics.json`.

## Pruébalo

```bash
cd examples/churn/project && pip install -e ".[dev]"
python -m churn.data && python -m churn.quality && python -m churn.train
```

Cambia `contact_cost_eur` a 40 en `project.yaml`, reentrena y compara `contact_rate`
y `saving_vs_best_naive`.
