"""Extrae la plantilla ml_tabular de un proyecto que ya funciona (examples/churn/project).

Las plantillas buenas no se diseñan en abstracto: se extraen de un proyecto real
y probado. Este script copia el proyecto, cambia el nombre del paquete por
{{ package }} y convierte los ficheros de texto en plantillas Jinja (.j2).
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "examples" / "churn" / "project"
DST = ROOT / "templates" / "ml_tabular"
SKIP = {"data", "artifacts", "reports", "__pycache__", ".pytest_cache", ".ruff_cache"}
TEXT = {".py", ".toml", ".yaml", ".yml", ".md"}


def main() -> None:
    if DST.exists():
        shutil.rmtree(DST)
    for f in SRC.rglob("*"):
        rel = f.relative_to(SRC)
        if f.is_dir() or any(p in SKIP or p.endswith(".egg-info") for p in rel.parts):
            continue
        parts = ["{{ package }}" if p == "churn" else p for p in rel.parts]
        out = DST.joinpath(*parts)
        out.parent.mkdir(parents=True, exist_ok=True)
        if f.suffix in TEXT:
            text = f.read_text(encoding="utf-8")
            if "{{" in text or "{%" in text or "{#" in text:
                raise SystemExit(f"{rel} contiene sintaxis Jinja; revisa antes de convertir")
            text = text.replace("CHURN_", "{{ package | upper }}_")
            text = re.sub(r"\bchurn\b", "{{ package }}", text)
            out.with_name(out.name + ".j2").write_text(text, encoding="utf-8")
        else:
            shutil.copyfile(f, out)
    for d in ("data", "reports"):
        (DST / d).mkdir(exist_ok=True)
        (DST / d / ".gitkeep").write_text("", encoding="utf-8")
    print(f"Plantilla generada en {DST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
