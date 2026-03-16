#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

APP_NAME="AJANAEmberDuel"
VERSION_TAG="${1:-$(date +%Y%m%d)}"
BUILD_INFO_FILE="$ROOT_DIR/.last_macos_build.env"

bash "$ROOT_DIR/scripts/build_macos_executable.sh"

if [[ ! -f "$BUILD_INFO_FILE" ]]; then
  echo "Erreur: infos de build introuvables ($BUILD_INFO_FILE)."
  exit 1
fi

# shellcheck source=/dev/null
source "$BUILD_INFO_FILE"

APP_PATH="${BUILD_DIST_DIR}/${APP_NAME}.app"
if [[ ! -d "$APP_PATH" ]]; then
  echo "Erreur: app introuvable: $APP_PATH"
  exit 1
fi

DMG_STAGE_DIR="${BUILD_DIST_DIR}/dmg_stage"
DMG_PATH="${BUILD_DIST_DIR}/${APP_NAME}-macos-${VERSION_TAG}.dmg"

rm -rf "$DMG_STAGE_DIR" "$DMG_PATH"
mkdir -p "$DMG_STAGE_DIR"

cp -R "$APP_PATH" "$DMG_STAGE_DIR/"
ln -s /Applications "$DMG_STAGE_DIR/Applications"

hdiutil create \
  -volname "$APP_NAME" \
  -srcfolder "$DMG_STAGE_DIR" \
  -ov \
  -format UDZO \
  "$DMG_PATH" >/dev/null

rm -rf "$DMG_STAGE_DIR"

echo ""
echo "DMG simple genere:"
echo "$DMG_PATH"
