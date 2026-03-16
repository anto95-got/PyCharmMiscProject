#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

VERSION_TAG="${1:-$(date +%Y.%m.%d)}"
OUTPUT_DIR="${OUTPUT_DIR:-$ROOT_DIR/dist}"
FALLBACK_OUTPUT_DIR="$ROOT_DIR/release_macos"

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

ACTUAL_OUTPUT_DIR="$(resolve_writable_dir "$OUTPUT_DIR" "$FALLBACK_OUTPUT_DIR")"
PKG_PATH="$ACTUAL_OUTPUT_DIR/AJANAEmberDuel-Installer-${VERSION_TAG}.pkg"

REQUIRE_TRUSTED_INSTALLER=1 \
OUTPUT_DIR="$ACTUAL_OUTPUT_DIR" \
bash "$ROOT_DIR/scripts/build_macos_setup.sh" "$VERSION_TAG"

if [[ ! -f "$PKG_PATH" ]]; then
  echo "Erreur: package introuvable: $PKG_PATH"
  exit 1
fi

echo "Verification Gatekeeper..."
if ! spctl -a -vv -t install "$PKG_PATH"; then
  echo "Erreur: package rejete par Gatekeeper."
  exit 1
fi

echo ""
echo "Release macOS prete pour distribution:"
echo "$PKG_PATH"
