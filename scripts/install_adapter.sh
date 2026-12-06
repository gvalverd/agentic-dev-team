#!/usr/bin/env bash
# Copia el adaptador de una herramienta en un proyecto destino.
#   scripts/install_adapter.sh claude-code /ruta/a/mi-proyecto
#   scripts/install_adapter.sh codex       /ruta/a/mi-proyecto
#   scripts/install_adapter.sh cursor      /ruta/a/mi-proyecto
set -euo pipefail
tool="${1:?herramienta: claude-code | codex | cursor}"
dest="${2:?carpeta del proyecto destino}"
src="$(cd "$(dirname "$0")/.." && pwd)/adapters/${tool}"
[ -d "$src" ] || { echo "No existe el adaptador ${tool}"; exit 1; }
cp -rn "$src"/. "$dest"/
echo "Adaptador ${tool} copiado en ${dest} (no se sobrescribe nada que ya existiera)."
