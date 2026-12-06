"""Ejecuta el notebook de principio a fin y compara sus métricas con las del repositorio.

Validación de la tarea T32: el notebook publicado debe reproducir exactamente lo que
dicen `project/reports/metrics.json` (tolerancia 0,001). Escribe el resultado en
`project/reports/kaggle_check.json` para el validador metric_threshold.

Uso (desde la raíz del repositorio, con el CSV descargado):
    python examples/churn/kaggle/check_notebook.py
"""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

import nbformat
from nbclient import NotebookClient

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
NB = HERE / "predicting-is-not-deciding.ipynb"
REPORT = HERE.parent / "project" / "reports"

KEYS = [("best", "cv_roc_auc_mean"), ("best", "test_roc_auc"), ("best", "test_brier"),
        ("calibration_max_gap",), ("decision", "saving_vs_best_naive")]
UPLIFT_KEYS = [("policy_value_eur", "uplift_estimado"), ("policy_value_eur", "oraculo"),
               ("experiment_design", "customers_per_arm")]


def dig(d: dict, keys: tuple[str, ...]) -> float:
    for k in keys:
        d = d[k]
    return float(d)


def main() -> None:
    with tempfile.TemporaryDirectory() as out:
        os.environ["CHURN_OUTPUT"] = out
        os.environ.setdefault("CHURN_DATA", str(ROOT / "examples/churn/project/data/raw/telco.csv"))
        nb = nbformat.read(NB, as_version=4)
        NotebookClient(nb, timeout=600, kernel_name="python3",
                       resources={"metadata": {"path": str(ROOT)}}).execute()
        got = json.loads((Path(out) / "notebook_metrics.json").read_text())
    ref = json.loads((REPORT / "metrics.json").read_text())
    diffs = {".".join(k): abs(dig(got, k) - dig(ref, k)) for k in KEYS}
    up_ref = json.loads((REPORT / "uplift.json").read_text())
    diffs.update({"uplift." + ".".join(k): abs(dig(got["uplift"], k) - dig(up_ref, k))
                  for k in UPLIFT_KEYS})
    errors = sum(o.get("output_type") == "error" for c in nb.cells for o in c.get("outputs", []))
    result = {"executed_cells": sum(c.cell_type == "code" for c in nb.cells),
              "error_outputs": errors, "max_abs_diff": max(diffs.values()), "diffs": diffs}
    (REPORT / "kaggle_check.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
