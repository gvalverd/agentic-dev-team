"""Validadores: cómo se comprueba que una tarea está bien hecha.

Cada validador devuelve un resultado con estado:
  passed   la comprobación se cumple
  failed   no se cumple: la tarea se reintenta o se escala
  pending  falta algo externo (aprobación humana, juez LLM sin modelo disponible)
  skipped  no aplica en este modo de ejecución
"""

from .core import VALIDATORS, ValidationContext, ValidationResult, run_validator

__all__ = ["VALIDATORS", "ValidationContext", "ValidationResult", "run_validator"]
