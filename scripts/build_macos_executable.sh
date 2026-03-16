#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ ! -x ".venv/bin/python" ]]; then
  echo "Erreur: environnement virtuel introuvable (.venv)."
  echo "Cree-le d'abord: python3.11 -m venv .venv"
  exit 1
fi

./.venv/bin/python -m pip install --upgrade pip pyinstaller

rm -rf build dist

./.venv/bin/pyinstaller \
  --noconfirm \
  --clean \
  --windowed \
  --onedir \
  --name "AJANAEmberDuel" \
  --add-data "assets:assets" \
  main.py

echo ""
echo "Build termine."
echo "Executable: $ROOT_DIR/dist/AJANAEmberDuel/AJANAEmberDuel"
