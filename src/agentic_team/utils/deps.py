"""Comprobación de dependencias: versión mínima declarada y licencia conocida.

Falla si una dependencia no declara versión mínima o si su licencia instalada
está en la lista de licencias que requieren revisión legal.
"""

from __future__ import annotations

import re
import sys
import tomllib
from importlib import metadata

REVIEW = re.compile(r"\b(A?GPL|SSPL|BUSL|Commons Clause)\b", re.I)


def check(pyproject: str) -> list[str]:
    data = tomllib.loads(open(pyproject, encoding="utf-8").read())
    deps = data.get("project", {}).get("dependencies", [])
    problems = []
    for dep in deps:
        name = re.split(r"[<>=!~\[ ;]", dep, maxsplit=1)[0]
        if not re.search(r"(>=|==|~=)", dep):
            problems.append(f"{name}: sin versión mínima")
        try:
            meta = metadata.metadata(name)
            lic = (meta.get("License-Expression") or meta.get("License") or "")[:80]
            if REVIEW.search(lic):
                problems.append(f"{name}: licencia a revisar ({lic})")
        except metadata.PackageNotFoundError:
            problems.append(f"{name}: no instalado, no se puede comprobar la licencia")
    return problems


def main() -> None:
    problems = check(sys.argv[1])
    for p in problems:
        print(p)
    print(f"{len(problems)} problemas")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
