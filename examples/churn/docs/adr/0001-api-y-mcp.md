# ADR 0001: misma lógica para API REST y herramienta MCP

> Rol: arquitecto de software (nivel frontier). Validación: secciones obligatorias
> y juez LLM con la rúbrica `config/rubrics/adr.yaml`.

## Contexto

El CRM necesita una API REST y los asistentes internos necesitan una herramienta MCP.
Si cada una tiene su propia lógica, tarde o temprano darán respuestas distintas para
el mismo cliente.

## Decisión

Un único contrato (`schema.py`, Pydantic con valores cerrados y `extra="forbid"`) y
una única función de puntuación (`service.py`). La API (FastAPI) y el servidor MCP
son capas finas que solo traducen la entrada y la salida.

## Alternativas

1. Solo API REST y que los agentes la llamen por HTTP. Más simple, pero el agente
   pierde la descripción tipada de la herramienta y hay que gestionar autenticación.
2. Solo MCP y que el CRM use un cliente MCP. Hoy pocos CRM lo soportan.
3. Lógica duplicada en cada capa. Descartada: riesgo de divergencia.

## Consecuencias

- Positivas: un cambio de contrato se prueba una vez; los tests de contrato cubren
  las dos salidas.
- Negativas: el servidor MCP carga el modelo en su propio proceso (memoria doble si
  ambos corren en la misma máquina). El SDK de MCP cambió de API en la versión 2
  (`FastMCP` → `MCPServer`), lo que obliga a mantener un import compatible.
- Coste de revertir: bajo; las capas son finas.
