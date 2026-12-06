"""De la probabilidad a la decisión: a quién contactar.

Predecir no es decidir. El modelo da una probabilidad de baja p; la decisión
compara lo que cuesta contactar con lo que se espera recuperar:

    contactar si  p · éxito · valor_cliente  >  coste_contacto

El umbral no es 0,5: depende del valor de cada cliente. Los parámetros son
supuestos de negocio (project.yaml) y deben acordarse con negocio.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .settings import settings


def customer_value(df: pd.DataFrame) -> np.ndarray:
    d = settings()["decision"]
    return df[d["value_column"]].to_numpy(dtype=float) * d["value_months"]


def should_contact(p: np.ndarray, value: np.ndarray) -> np.ndarray:
    d = settings()["decision"]
    return p * d["retention_success_rate"] * value > d["contact_cost_eur"]


def realised_cost(contact: np.ndarray, y: np.ndarray, value: np.ndarray) -> float:
    """Coste esperado de una política, con las bajas reales del conjunto de test."""
    d = settings()["decision"]
    c, s = d["contact_cost_eur"], d["retention_success_rate"]
    lost_if_contacted = y * (1 - s) * value
    lost_if_not = y * value
    cost = np.where(contact, c + lost_if_contacted, lost_if_not)
    return float(cost.sum())


def evaluate_policy(p: np.ndarray, y: np.ndarray, value: np.ndarray) -> dict:
    policy = realised_cost(should_contact(p, value), y, value)
    everyone = realised_cost(np.ones_like(y, dtype=bool), y, value)
    nobody = realised_cost(np.zeros_like(y, dtype=bool), y, value)
    best_naive = min(everyone, nobody)
    return {
        "assumptions": settings()["decision"],
        "cost_policy_eur": round(policy, 2),
        "cost_contact_everyone_eur": round(everyone, 2),
        "cost_contact_nobody_eur": round(nobody, 2),
        "saving_vs_best_naive": round(best_naive - policy, 2),
        "contact_rate": round(float(should_contact(p, value).mean()), 4),
    }
