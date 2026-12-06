"""Genera el notebook de Kaggle a partir del código y la narrativa del repositorio.

Una sola fuente de verdad: el notebook no reescribe el código, lo copia de los
módulos de `project/src/churn` quitando los imports relativos y los `main()`.
La narrativa sale de `narrative.md`. Así, si cambia el código o el texto, se
regenera y la validación comprueba que reproduce las mismas métricas.

Uso:
    python examples/churn/kaggle/build_notebook.py
"""

from __future__ import annotations

import ast
import json
import re
from pathlib import Path

import nbformat
import yaml
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent / "project"
SRC = PROJECT / "src" / "churn"
OUT = HERE / "predicting-is-not-deciding.ipynb"
MODULES = ["data.py", "features.py", "decision.py", "train.py", "ltv.py", "uplift.py"]


def strip_module(path: Path) -> str:
    """Quita imports relativos, main() y el bloque if __name__ == '__main__'."""
    text = path.read_text(encoding="utf-8")
    tree = ast.parse(text)
    drop: set[int] = set()
    for node in tree.body:
        is_rel_import = isinstance(node, ast.ImportFrom) and node.level > 0
        is_main = isinstance(node, ast.FunctionDef) and node.name == "main"
        is_guard = (isinstance(node, ast.If) and isinstance(node.test, ast.Compare)
                    and getattr(node.test.left, "id", "") == "__name__")
        is_future = isinstance(node, ast.ImportFrom) and node.module == "__future__"
        if is_rel_import or is_main or is_guard or is_future:
            drop.update(range(node.lineno, (node.end_lineno or node.lineno) + 1))
    lines = [ln for i, ln in enumerate(text.splitlines(), start=1) if i not in drop]
    code = "\n".join(lines).strip() + "\n"
    return re.sub(r"\n{3,}", "\n\n\n", code)


def sections() -> dict[str, str]:
    text = (HERE / "narrative.md").read_text(encoding="utf-8")
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    parts = re.split(r"^## ", text, flags=re.M)
    out = {"_title": parts[0].strip()}
    for p in parts[1:]:
        head, _, body = p.partition("\n")
        out[head.strip()] = f"## {head.strip()}\n\n{body.strip()}"
    return out


SETUP = '''import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

# Case configuration (copied from project/project.yaml when the notebook is built)
CONFIG = json.loads(r"""{config}""")

# Data: on Kaggle, the attached dataset (wherever Kaggle mounts it);
# elsewhere, CHURN_DATA or the project copy.
CANDIDATES = [
    *sorted(Path("/kaggle/input").rglob("*Telco*Churn*.csv")),
    os.environ.get("CHURN_DATA", ""),
    "examples/churn/project/data/raw/telco.csv",
]
found = [Path(p) for p in CANDIDATES if p and Path(p).exists()]
if not found:
    raise FileNotFoundError("Add the dataset 'Telco Customer Churn' (BlastChar) as input.")
DATA = found[0]
KAGGLE_WORKING = Path("/kaggle/working")
OUTPUT = Path(os.environ.get("CHURN_OUTPUT", KAGGLE_WORKING if KAGGLE_WORKING.exists() else "."))


def settings():
    return CONFIG


def path(rel):
    return OUTPUT / rel


print("Data:", DATA)'''

RUN_DATA = '''raw = load_raw(DATA)
schema_errors = check_schema(raw)
df, cleaning_log = clean(raw)
print("rows:", len(raw), "| schema errors:", schema_errors or "none")
print("duplicated ids:", int(raw[CONFIG["id_column"]].duplicated().sum()))
print("cleaning:", cleaning_log, "| nulls after cleaning:", int(df.isna().sum().sum()))
print("churn rate:", round((raw["Churn"] == "Yes").mean(), 4))'''

RUN_TRAIN = '''model, metrics = train(df)
pd.DataFrame(metrics["candidates"]).T'''

RUN_COMPLIANCE = '''used = list(model.named_steps["prep"].feature_names_in_)
forbidden = set(CONFIG["sensitive_features"]) | {CONFIG["id_column"], CONFIG["target"]["column"]}
violations = sorted(forbidden & set(used))
print("features used:", len(used), "| forbidden found:", violations or "none")
assert not violations'''

RUN_BEST = '''pd.Series(metrics["best"])'''

RUN_CALIBRATION = '''import matplotlib.pyplot as plt

cal = pd.DataFrame(metrics["calibration_by_decile"])
fig, ax = plt.subplots(figsize=(5, 5))
ax.plot([0, 1], [0, 1], "--", color="grey", label="perfect calibration")
ax.plot(cal["predicted"], cal["observed"], "o-", label="model (test deciles)")
ax.set_xlabel("mean predicted churn probability")
ax.set_ylabel("observed churn rate")
ax.legend()
plt.show()
print("max gap between predicted and observed:", metrics["calibration_max_gap"])'''

RUN_DECISION = '''pd.Series(metrics["decision"]).drop("assumptions")'''

RUN_SENSITIVITY = '''x, y = split_xy(df)
split = CONFIG["split"]
_, x_te, _, y_te = train_test_split(x, y, test_size=split["test_size"], stratify=y,
                                    random_state=split["random_state"])
p_test = model.predict_proba(x_te)[:, 1]
value_test = customer_value(df.loc[x_te.index])
sens = pd.DataFrame(sensitivity(p_test, y_te.to_numpy(), value_test,
                                contact_costs=[5, 10, 20, 40, 80],
                                success_rates=[0.15, 0.30, 0.50]))
table = sens.pivot(index="contact_cost_eur", columns="retention_success_rate",
                   values="saving_vs_best_naive_pct")
table.columns = [f"success {int(c * 100)} %" for c in table.columns]
table.index.name = "contact cost (EUR)"
table.round(2)'''

RUN_SENS_PLOT = '''fig, ax = plt.subplots(figsize=(6, 4))
for s, g in sens.groupby("retention_success_rate"):
    ax.plot(g["contact_cost_eur"], g["saving_vs_best_naive_pct"], "o-",
            label=f"success {int(s * 100)} %")
ax.set_xlabel("cost per contact (EUR)")
ax.set_ylabel("saving vs best trivial policy (%)")
ax.set_title("Where the model pays off depends on cost and success rate")
ax.legend()
plt.show()'''

RUN_LTV = '''x_all, _ = split_xy(df)
p_all = model.predict_proba(x_all)[:, 1]
value_all = ltv(df["MonthlyCharges"].to_numpy(dtype=float), p_all)
pd.Series(value_all).describe(percentiles=[0.1, 0.5, 0.9]).round(1)'''

RUN_UPLIFT = '''# SIMULATED experiment: invented effects, used only to show the method.
uplift_result = run(df)
print(uplift_result["warning"])
pd.Series(uplift_result["segments_true"], name="customers (simulated truth)")'''

RUN_SEGMENTS = '''pd.DataFrame(uplift_result["learner_selection_ips"]).T.assign(
    true_value_eur=pd.Series(uplift_result["true_value_by_learner_eur"]))'''

RUN_POLICIES = '''pol = pd.DataFrame({
    "value_eur (vs doing nothing)": uplift_result["policy_value_eur"],
    "sleeping dogs contacted": uplift_result["sleeping_dogs_contacted"],
})
print("actions chosen by the uplift policy:", uplift_result["actions_uplift"])
pol'''

RUN_DESIGN = '''pd.Series(uplift_result["experiment_design"])'''

RUN_FAIRNESS = '''pd.Series(uplift_result["fairness"])'''

SAVE = '''summary = {
    "best": metrics["best"],
    "lift_over_dummy_roc_auc": metrics["lift_over_dummy_roc_auc"],
    "calibration_max_gap": metrics["calibration_max_gap"],
    "decision": {k: v for k, v in metrics["decision"].items() if k != "assumptions"},
    "uplift": {k: uplift_result[k] for k in ("policy_value_eur", "experiment_design")},
}
(OUTPUT / "notebook_metrics.json").write_text(json.dumps(summary, indent=2))
summary["best"]'''


def build() -> Path:
    cfg = yaml.safe_load((PROJECT / "project.yaml").read_text(encoding="utf-8"))
    s = sections()
    code = {m: strip_module(SRC / m) for m in MODULES}
    cells = [
        new_markdown_cell(s["_title"]),
        new_markdown_cell(s["Predicting is not deciding"]),
        new_code_cell(SETUP.replace("{config}", json.dumps(cfg, ensure_ascii=False, indent=1))),
        new_markdown_cell("### Code from the repository\n\nThe next four cells are the "
                          "project modules (`data`, `features`, `decision`, `train`), copied "
                          "verbatim except for relative imports."),
        *[new_code_cell(f"# --- {m} ---\n{code[m]}") for m in MODULES],
        new_markdown_cell(s["The data, and one cleaning decision"]),
        new_code_cell(RUN_DATA),
        new_markdown_cell(s["Validating without fooling ourselves"]),
        new_code_cell(RUN_TRAIN),
        new_code_cell(RUN_BEST),
        new_markdown_cell(s["What the model is not allowed to use"]),
        new_code_cell(RUN_COMPLIANCE),
        new_markdown_cell(s["Is a 30 % really a 30 %? Calibration"]),
        new_code_cell(RUN_CALIBRATION),
        new_markdown_cell(s["From probability to a contact decision"]),
        new_code_cell(RUN_DECISION),
        new_markdown_cell(s["When does the model actually pay off? Sensitivity"]),
        new_code_cell(RUN_SENSITIVITY),
        new_code_cell(RUN_SENS_PLOT),
        new_markdown_cell("# Part 2. Whose decision changes if we act?"),
        new_markdown_cell(s["Who is missing from this data"]),
        new_markdown_cell(s["What a customer is worth (LTV)"]),
        new_code_cell(RUN_LTV),
        new_markdown_cell(s["Four kinds of customers"]),
        new_markdown_cell(s["Why the actions must be random"]),
        new_markdown_cell(s["A simulated experiment (clearly labelled)"]),
        new_code_cell(RUN_UPLIFT),
        new_code_cell(RUN_SEGMENTS),
        new_markdown_cell(s["Which action for whom"]),
        new_code_cell(RUN_POLICIES),
        new_markdown_cell(s["Designing the real experiment"]),
        new_code_cell(RUN_DESIGN),
        new_markdown_cell(s["Risks of acting per customer"]),
        new_code_cell(RUN_FAIRNESS),
        new_markdown_cell(s["How this notebook was built: a team of agents"]),
        new_markdown_cell(s["What this dataset can't do"]),
        new_markdown_cell(s["Limitations"]),
        new_code_cell(SAVE),
    ]
    nb = new_notebook(cells=cells, metadata={
        "kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
        "language_info": {"name": "python"},
    })
    nbformat.write(nb, OUT)
    return OUT


if __name__ == "__main__":
    print(f"Notebook generado: {build().relative_to(HERE.parents[2])}")
