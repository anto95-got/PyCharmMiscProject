#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SOURCE_PNG="${1:-$ROOT_DIR/assets/branding/logo.png}"
OUTPUT_ICNS="${2:-$ROOT_DIR/assets/branding/logo.icns}"

if [[ ! -f "$SOURCE_PNG" ]]; then
  echo "Erreur: logo source introuvable: $SOURCE_PNG"
  exit 1
fi

if ! command -v sips >/dev/null 2>&1; then
  echo "Erreur: commande 'sips' introuvable."
  exit 1
fi

if ! command -v iconutil >/dev/null 2>&1; then
  echo "Erreur: commande 'iconutil' introuvable."
  exit 1
fi

mkdir -p "$(dirname "$OUTPUT_ICNS")"

TMP_DIR="$(mktemp -d)"
ICONSET_DIR="$TMP_DIR/AppIcon.iconset"
mkdir -p "$ICONSET_DIR"

cleanup() {
  rm -rf "$TMP_DIR"
}
trap cleanup EXIT

for base_size in 16 32 128 256 512; do
  sips -z "$base_size" "$base_size" "$SOURCE_PNG" \
    --out "$ICONSET_DIR/icon_${base_size}x${base_size}.png" >/dev/null

  retina_size=$((base_size * 2))
  sips -z "$retina_size" "$retina_size" "$SOURCE_PNG" \
    --out "$ICONSET_DIR/icon_${base_size}x${base_size}@2x.png" >/dev/null
done

iconutil -c icns "$ICONSET_DIR" -o "$OUTPUT_ICNS"
echo "Icone macOS generee: $OUTPUT_ICNS"
