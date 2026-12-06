# Riesgos funcionales de la decisión de contacto

> Rol: gestión (nivel medium). Validación: secciones obligatorias.

## Riesgo

1. Los supuestos económicos (10 € por contacto, 30 % de éxito, 12 meses de valor) no
   son de negocio: con otros valores cambia a quién se llama.
2. Con estos supuestos la política contacta al 72 % de los clientes: casi lo mismo
   que llamar a todos. El ahorro frente a esa política es pequeño (unos 2.900 € en el
   conjunto de test).
3. Datos sin fechas: el rendimiento en clientes futuros puede ser peor.

## Probabilidad

1. Alta mientras negocio no valide los parámetros.
2. Alta: se ve en `reports/metrics.json` (`contact_rate`).
3. Media.

## Impacto

1. Alto: decide el gasto del equipo de retención.
2. Medio: el modelo apenas cambia la decisión frente a la política simple.
3. Medio.

## Mitigación

1. Taller con negocio para fijar coste, tasa de éxito y valor; recalcular.
2. Análisis de sensibilidad: repetir la decisión con varios valores de coste y éxito
   y enseñar en qué rango el modelo aporta de verdad.
3. En datos reales, validación con corte temporal antes de usar en producción.
