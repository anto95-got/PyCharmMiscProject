#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

BUILD_INFO_FILE="$ROOT_DIR/.last_macos_build.env"
DEFAULT_WORK_DIR="$ROOT_DIR/build"
DEFAULT_DIST_DIR="$ROOT_DIR/dist"
FALLBACK_ROOT="$ROOT_DIR/release_macos"

REQUESTED_WORK_DIR="${BUILD_WORK_DIR:-$DEFAULT_WORK_DIR}"
REQUESTED_DIST_DIR="${BUILD_DIST_DIR:-$DEFAULT_DIST_DIR}"

resolve_writable_dir() {
  local requested="$1"
  local fallback="$2"

  if [[ -e "$requested" ]]; then
    if [[ -w "$requested" ]]; then
      printf "%s" "$requested"
      return 0
    fi
  else
    local parent
    parent="$(dirname "$requested")"
    if [[ -d "$parent" && -w "$parent" ]]; then
      printf "%s" "$requested"
      return 0
    fi
  fi

  mkdir -p "$fallback"
  printf "%s" "$fallback"
}

ACTUAL_WORK_DIR="$(resolve_writable_dir "$REQUESTED_WORK_DIR" "$FALLBACK_ROOT/build")"
ACTUAL_DIST_DIR="$(resolve_writable_dir "$REQUESTED_DIST_DIR" "$FALLBACK_ROOT/dist")"

if [[ "$ACTUAL_WORK_DIR" != "$REQUESTED_WORK_DIR" ]]; then
  echo "Info: build dir non accessible, fallback vers $ACTUAL_WORK_DIR"
fi
if [[ "$ACTUAL_DIST_DIR" != "$REQUESTED_DIST_DIR" ]]; then
  echo "Info: dist dir non accessible, fallback vers $ACTUAL_DIST_DIR"
fi

if [[ ! -x ".venv/bin/python" ]]; then
  echo "Erreur: environnement virtuel introuvable (.venv)."
  echo "Cree-le d'abord: python3.11 -m venv .venv"
  exit 1
fi

./.venv/bin/python -m pip install --upgrade pip pyinstaller

ICON_SOURCE="$ROOT_DIR/assets/branding/logo.png"
ICON_ICNS="$ROOT_DIR/assets/branding/logo.icns"
ICON_ICNS_REL="assets/branding/logo.icns"
PYINSTALLER_ICON_ARGS=()

if [[ -f "$ICON_SOURCE" ]]; then
  bash "$ROOT_DIR/scripts/generate_macos_icon.sh" "$ICON_SOURCE" "$ICON_ICNS"
  PYINSTALLER_ICON_ARGS=(--icon "$ICON_ICNS_REL")
else
  echo "Info: logo source non trouve ($ICON_SOURCE). Build sans icone custom."
fi

if ! rm -rf "$ACTUAL_WORK_DIR" "$ACTUAL_DIST_DIR" 2>/dev/null; then
  ALT_WORK_DIR="$FALLBACK_ROOT/build"
  ALT_DIST_DIR="$FALLBACK_ROOT/dist"
  echo "Info: nettoyage impossible sur les dossiers demandes, fallback force."
  echo "WORK fallback: $ALT_WORK_DIR"
  echo "DIST fallback: $ALT_DIST_DIR"
  ACTUAL_WORK_DIR="$ALT_WORK_DIR"
  ACTUAL_DIST_DIR="$ALT_DIST_DIR"
  if ! rm -rf "$ACTUAL_WORK_DIR" "$ACTUAL_DIST_DIR" 2>/dev/null; then
    echo "Erreur: impossible de nettoyer les dossiers de build."
    echo "WORK=$ACTUAL_WORK_DIR"
    echo "DIST=$ACTUAL_DIST_DIR"
    exit 1
  fi
fi

mkdir -p "$ACTUAL_WORK_DIR" "$ACTUAL_DIST_DIR"

./.venv/bin/pyinstaller \
  --noconfirm \
  --clean \
  --windowed \
  --onedir \
  --workpath "$ACTUAL_WORK_DIR" \
  --distpath "$ACTUAL_DIST_DIR" \
  --name "AJANAEmberDuel" \
  --add-data "assets:assets" \
  "${PYINSTALLER_ICON_ARGS[@]}" \
  main.py

cat > "$BUILD_INFO_FILE" <<EOF
BUILD_WORK_DIR=$ACTUAL_WORK_DIR
BUILD_DIST_DIR=$ACTUAL_DIST_DIR
EOF

echo ""
echo "Build termine."
echo "Executable: $ACTUAL_DIST_DIR/AJANAEmberDuel/AJANAEmberDuel"
