# 1. Por qué no se programa desde el chat

## El problema

Pedirle código a un asistente en un chat funciona para piezas pequeñas. En un
proyecto completo aparecen tres problemas:

1. **Coste.** Todo va al modelo más caro, también lo que no necesita IA.
2. **Memoria.** Lo acordado vive en la conversación y se pierde al cerrarla.
3. **Calidad.** Nadie comprueba de forma sistemática que lo hecho cumple lo pedido.

## La respuesta: un proceso, no un chat

Un *harness* (arnés) es el sistema que rodea a los modelos: decide qué tarea va a
qué modelo, con qué instrucciones, cómo se comprueba el resultado y qué pasa si
falla. Este repositorio es un arnés pequeño y completo:

```
petición → definición (agente de producto) → backlog (Jira)
        → orquestador → enrutador → rol + nivel de modelo → ejecución
        → validación → (reintento | escalado | persona) → Git + logs
```

## La métrica que manda

**Coste por tarea resuelta**, no coste por llamada ni coste total. Una llamada
barata que falla y obliga a repetir sale cara. Por eso cada evento de la traza
(`runs/*.jsonl`) lleva el nivel, los tokens y el resultado de la validación.

Ejemplo público: Bending Spoons contó en sus resultados del tercer trimestre de
2026 que enruta la mayoría de las tareas a modelos open-weight alojados por ellos
y reserva los modelos cerrados para lo complejo y la supervisión. Su coste por
pull request bajó, aunque el gasto por ingeniero subió porque hacen muchas más.

## Pruébalo

```bash
pip install -e ".[dev]"
agentic catalog                                   # roles, tareas, niveles y validadores
agentic plan examples/churn/backlog.yaml --why    # qué nivel recibe cada tarea y por qué
```
