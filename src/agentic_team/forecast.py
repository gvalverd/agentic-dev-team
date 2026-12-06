"""Previsión de plazo y desvío con un modelo estadístico clásico (no un LLM).

Método: simulación de Monte Carlo sobre la velocidad histórica del equipo.
En cada simulación se sortean días de trabajo de la historia (con reemplazo)
hasta completar los puntos pendientes. Con miles de simulaciones se obtiene
una distribución de días hasta terminar, y de ella los percentiles P50 y P80.

Por qué no un LLM: la pregunta es numérica y hay datos. Un LLM no aporta
nada aquí y su respuesta no sería reproducible ni calibrada.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

import yaml

from .backlog import load_backlog


def simulate(remaining_points: float, daily_velocity: list[float], runs: int = 10_000,
             seed: int = 7, max_days: int = 3650) -> list[int]:
    if not daily_velocity or max(daily_velocity) <= 0:
        raise ValueError("La historia de velocidad necesita algún día con puntos > 0")
    rng = random.Random(seed)  # noqa: S311  (simulación, no criptografía)
    out = []
    for _ in range(runs):
        done, days = 0.0, 0
        while done < remaining_points and days < max_days:
            done += rng.choice(daily_velocity)
            days += 1
        out.append(days)
    return sorted(out)


def percentile(sorted_values: list[int], q: float) -> int:
    idx = min(len(sorted_values) - 1, max(0, round(q * (len(sorted_values) - 1))))
    return sorted_values[idx]


def forecast(backlog_path: str, history_path: str, planned_days: int | None = None) -> dict:
    bl = load_backlog(backlog_path)
    hist = yaml.safe_load(Path(history_path).read_text(encoding="utf-8"))
    velocity = [float(v) for v in hist["daily_points"]]
    remaining = sum(t.points for t in bl.tasks)
    days = simulate(remaining, velocity)
    p50, p80, p95 = (percentile(days, q) for q in (0.5, 0.8, 0.95))
    result = {
        "method": "montecarlo_velocity",
        "history_source": hist.get("source", "desconocida"),
        "remaining_points": remaining,
        "p50_days": p50,
        "p80_days": p80,
        "p95_days": p95,
    }
    if planned_days is not None:
        result["planned_days"] = planned_days
        result["prob_on_time"] = round(sum(d <= planned_days for d in days) / len(days), 3)
        result["deviation_p80_days"] = p80 - planned_days
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description="Previsión de plazo por Monte Carlo")
    ap.add_argument("--backlog", required=True)
    ap.add_argument("--history", required=True)
    ap.add_argument("--planned-days", type=int)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = forecast(a.backlog, a.history, a.planned_days)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
