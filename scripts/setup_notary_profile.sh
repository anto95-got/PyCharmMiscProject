#!/usr/bin/env bash
set -euo pipefail

PROFILE_NAME="${1:-AJANA_NOTARY}"

if ! xcrun --find notarytool >/dev/null 2>&1; then
  echo "Erreur: notarytool introuvable. Installe les outils Xcode."
  exit 1
fi

echo "Configuration du profil notarytool: $PROFILE_NAME"
echo ""
read -r -p "Apple ID: " APPLE_ID
read -r -p "Team ID: " TEAM_ID
read -r -s -p "App-specific password: " APP_PASSWORD
echo ""

xcrun notarytool store-credentials "$PROFILE_NAME" \
  --apple-id "$APPLE_ID" \
  --team-id "$TEAM_ID" \
  --password "$APP_PASSWORD"

echo "Profil notary configure: $PROFILE_NAME"
