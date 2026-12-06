"""Informe de complejidad: funciones largas o muy ramificadas, candidatas a refactor.

Se calcula con el árbol sintáctico de Python (módulo ast), sin IA. El modelo
mediano solo entra después, para proponer cómo partir lo que este informe señala.
"""

from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path

BRANCHES = (ast.If, ast.For, ast.While, ast.Try, ast.With, ast.BoolOp, ast.IfExp, ast.Match)


def analyse(root: Path) -> dict:
    funcs = []
    for f in sorted(root.rglob("*.py")):
        if any(p in {".venv", "__pycache__"} for p in f.parts):
            continue
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                lines = (node.end_lineno or node.lineno) - node.lineno + 1
                branches = sum(isinstance(n, BRANCHES) for n in ast.walk(node))
                funcs.append({"file": str(f.relative_to(root)), "function": node.name,
                              "lines": lines, "cyclomatic_approx": branches + 1})
    funcs.sort(key=lambda d: (d["lines"], d["cyclomatic_approx"]), reverse=True)
    return {
        "functions": len(funcs),
        "max_function_lines": max((d["lines"] for d in funcs), default=0),
        "max_cyclomatic_approx": max((d["cyclomatic_approx"] for d in funcs), default=0),
        "top_candidates": funcs[:10],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = analyse(Path(a.root))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{res['functions']} funciones; máx. {res['max_function_lines']} líneas")


if __name__ == "__main__":
    main()
