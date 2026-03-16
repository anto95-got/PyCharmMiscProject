#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

APP_NAME="AJANAEmberDuel"
APP_BUNDLE="${APP_NAME}.app"
IDENT_BASE="com.ajana.emberduel"

VERSION_TAG="${1:-$(date +%Y.%m.%d)}"
KEEP_INSTALLER_WORK="${KEEP_INSTALLER_WORK:-0}"
MAC_APP_SIGN_IDENTITY="${MAC_APP_SIGN_IDENTITY:-}"
MAC_INSTALLER_SIGN_IDENTITY="${MAC_INSTALLER_SIGN_IDENTITY:-}"
MAC_NOTARY_PROFILE="${MAC_NOTARY_PROFILE:-}"
REQUIRE_TRUSTED_INSTALLER="${REQUIRE_TRUSTED_INSTALLER:-0}"
OUTPUT_DIR="${OUTPUT_DIR:-$ROOT_DIR/dist}"

BUILD_INFO_FILE="$ROOT_DIR/.last_macos_build.env"
REQUESTED_BUILD_WORK_DIR="${BUILD_WORK_DIR:-$ROOT_DIR/build}"
REQUESTED_BUILD_DIST_DIR="${BUILD_DIST_DIR:-$ROOT_DIR/dist}"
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
if [[ "$ACTUAL_OUTPUT_DIR" != "$OUTPUT_DIR" ]]; then
  echo "Info: output dir non accessible, fallback vers $ACTUAL_OUTPUT_DIR"
fi
OUTPUT_PKG="$ACTUAL_OUTPUT_DIR/${APP_NAME}-Installer-${VERSION_TAG}.pkg"

APP_PATH=""
WORK_DIR="$ACTUAL_OUTPUT_DIR/installer_work"
PKG_DIR="$WORK_DIR/pkgs"
RES_DIR="$WORK_DIR/resources"

APP_PAYLOAD_DIR="$WORK_DIR/payload_app/Applications"
EMPTY_PAYLOAD_DIR="$WORK_DIR/payload_empty"

SHORTCUT_SCRIPTS_DIR="$WORK_DIR/scripts_shortcut"
LAUNCH_SCRIPTS_DIR="$WORK_DIR/scripts_launch"

APP_COMPONENT_PKG="$PKG_DIR/app.pkg"
SHORTCUT_COMPONENT_PKG="$PKG_DIR/desktop_shortcut.pkg"
LAUNCH_COMPONENT_PKG="$PKG_DIR/launch_after_install.pkg"
DIST_XML="$WORK_DIR/Distribution.xml"

BUILD_WORK_DIR="$REQUESTED_BUILD_WORK_DIR" \
BUILD_DIST_DIR="$REQUESTED_BUILD_DIST_DIR" \
bash "$ROOT_DIR/scripts/build_macos_executable.sh"

if [[ ! -f "$BUILD_INFO_FILE" ]]; then
  echo "Erreur: infos de build introuvables ($BUILD_INFO_FILE)."
  exit 1
fi

# shellcheck source=/dev/null
source "$BUILD_INFO_FILE"
APP_PATH="${BUILD_DIST_DIR}/${APP_BUNDLE}"

if [[ ! -d "$APP_PATH" ]]; then
  echo "Erreur: app introuvable: $APP_PATH"
  exit 1
fi

auto_detect_identity() {
  local policy="$1"
  local label="$2"
  security find-identity -v -p "$policy" 2>/dev/null \
    | grep "$label" \
    | sed -E 's/^[[:space:]]*[0-9]+\) [A-F0-9]+ "(.*)"/\1/' \
    | head -n 1 || true
}

if [[ -z "$MAC_APP_SIGN_IDENTITY" ]]; then
  MAC_APP_SIGN_IDENTITY="$(auto_detect_identity "codesigning" "Developer ID Application:")"
fi

if [[ -z "$MAC_INSTALLER_SIGN_IDENTITY" ]]; then
  MAC_INSTALLER_SIGN_IDENTITY="$(auto_detect_identity "basic" "Developer ID Installer:")"
fi

if [[ -z "$MAC_NOTARY_PROFILE" ]] && xcrun --find notarytool >/dev/null 2>&1; then
  if xcrun notarytool list-keychain-profiles 2>/dev/null | grep -Fq "AJANA_NOTARY"; then
    MAC_NOTARY_PROFILE="AJANA_NOTARY"
  fi
fi

if [[ "$REQUIRE_TRUSTED_INSTALLER" == "1" ]]; then
  if [[ -z "$MAC_APP_SIGN_IDENTITY" ]]; then
    echo "Erreur: certificat 'Developer ID Application' introuvable."
    exit 1
  fi
  if [[ -z "$MAC_INSTALLER_SIGN_IDENTITY" ]]; then
    echo "Erreur: certificat 'Developer ID Installer' introuvable."
    exit 1
  fi
  if [[ -z "$MAC_NOTARY_PROFILE" ]]; then
    echo "Erreur: profil notarytool introuvable (MAC_NOTARY_PROFILE)."
    echo "Cree-le une fois:"
    echo "xcrun notarytool store-credentials AJANA_NOTARY --apple-id <APPLE_ID> --team-id <TEAM_ID> --password <APP_SPECIFIC_PASSWORD>"
    exit 1
  fi
fi

echo "Config signature app: ${MAC_APP_SIGN_IDENTITY:-non configuree}"
echo "Config signature installer: ${MAC_INSTALLER_SIGN_IDENTITY:-non configuree}"
echo "Config notarisation: ${MAC_NOTARY_PROFILE:-non configuree}"

if [[ -n "$MAC_APP_SIGN_IDENTITY" ]]; then
  echo "Signature app avec: $MAC_APP_SIGN_IDENTITY"
  /usr/bin/codesign \
    --force \
    --deep \
    --options runtime \
    --timestamp \
    --sign "$MAC_APP_SIGN_IDENTITY" \
    "$APP_PATH"
  /usr/bin/codesign --verify --deep --strict --verbose=2 "$APP_PATH"
fi

if [[ -n "$MAC_INSTALLER_SIGN_IDENTITY" && -z "$MAC_APP_SIGN_IDENTITY" ]]; then
  echo "Attention: installer signe mais app non signee (ouverture app peut etre bloquee)."
fi

rm -rf "$WORK_DIR"
mkdir -p "$PKG_DIR" "$RES_DIR" "$APP_PAYLOAD_DIR" "$EMPTY_PAYLOAD_DIR" "$SHORTCUT_SCRIPTS_DIR" "$LAUNCH_SCRIPTS_DIR"

cp -R "$APP_PATH" "$APP_PAYLOAD_DIR/"

cat > "$RES_DIR/welcome.html" <<'HTML'
<!doctype html>
<html lang="fr">
  <head>
    <meta charset="utf-8">
    <style>
      body { font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif; color: #0d2238; padding: 22px; }
      h1 { margin: 0 0 10px 0; color: #103a66; }
      p { line-height: 1.5; }
      ul { margin-top: 8px; line-height: 1.5; }
    </style>
  </head>
  <body>
    <h1>Bienvenue dans AJANA Ember Duel</h1>
    <p>Ce setup va installer le jeu dans <strong>/Applications</strong>.</p>
    <ul>
      <li>Installation principale du jeu</li>
      <li>Option alias Bureau (facultative)</li>
      <li>Option lancement auto apres install (facultative)</li>
    </ul>
  </body>
</html>
HTML

cat > "$RES_DIR/readme.html" <<'HTML'
<!doctype html>
<html lang="fr">
  <head>
    <meta charset="utf-8">
    <style>
      body { font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif; color: #0d2238; padding: 22px; }
      h1 { margin: 0 0 10px 0; color: #103a66; }
      p, li { line-height: 1.5; }
    </style>
  </head>
  <body>
    <h1>Informations</h1>
    <p>Le jeu sauvegarde ses donnees utilisateur ici:</p>
    <p><code>~/Library/Application Support/AJANA_Ember_Duel/ajana_ember_duel.db</code></p>
    <p>En cas de blocage macOS a la premiere ouverture:</p>
    <ul>
      <li>Clic droit sur l'application</li>
      <li>Cliquer <strong>Ouvrir</strong></li>
    </ul>
  </body>
</html>
HTML

cat > "$RES_DIR/conclusion.html" <<'HTML'
<!doctype html>
<html lang="fr">
  <head>
    <meta charset="utf-8">
    <style>
      body { font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", Arial, sans-serif; color: #0d2238; padding: 22px; }
      h1 { margin: 0 0 10px 0; color: #103a66; }
      p { line-height: 1.5; }
    </style>
  </head>
  <body>
    <h1>Installation terminee</h1>
    <p>AJANA Ember Duel est installe dans Applications.</p>
    <p>Bon duel.</p>
  </body>
</html>
HTML

cat > "$RES_DIR/license.txt" <<'TXT'
AJANA Ember Duel - Conditions d'utilisation

En installant ce logiciel, vous acceptez les conditions suivantes:

1. Vous utilisez AJANA Ember Duel a vos propres risques.
2. Ce logiciel est fourni "tel quel", sans garantie.
3. Les ressources graphiques/audio integrees restent la propriete de leurs auteurs.
4. Toute redistribution doit conserver les mentions de credits applicables.
5. L'utilisateur est responsable du respect des lois locales d'utilisation logicielle.

Si vous n'acceptez pas ces conditions, annulez l'installation.
TXT

cat > "$SHORTCUT_SCRIPTS_DIR/postinstall" <<'SH'
#!/bin/bash
set -euo pipefail

APP_PATH="/Applications/AJANAEmberDuel.app"
CONSOLE_USER="$(stat -f%Su /dev/console || true)"

if [[ -z "${CONSOLE_USER}" || "${CONSOLE_USER}" == "root" ]]; then
  exit 0
fi

USER_HOME="$(dscl . -read "/Users/${CONSOLE_USER}" NFSHomeDirectory 2>/dev/null | awk '{print $2}')"
if [[ -z "${USER_HOME}" ]]; then
  exit 0
fi

DESKTOP_PATH="${USER_HOME}/Desktop"
if [[ ! -d "${DESKTOP_PATH}" || ! -d "${APP_PATH}" ]]; then
  exit 0
fi

/usr/bin/su -l "${CONSOLE_USER}" -c "/usr/bin/osascript <<'APPLESCRIPT'
tell application \"Finder\"
  set desktopFolder to POSIX file \"${DESKTOP_PATH}\" as alias
  set appItem to POSIX file \"${APP_PATH}\" as alias
  if not (exists file \"AJANA Ember Duel\" of desktopFolder) then
    make alias file to appItem at desktopFolder with properties {name:\"AJANA Ember Duel\"}
  end if
end tell
APPLESCRIPT" || true

exit 0
SH

cat > "$LAUNCH_SCRIPTS_DIR/postinstall" <<'SH'
#!/bin/bash
set -euo pipefail

APP_PATH="/Applications/AJANAEmberDuel.app"
CONSOLE_USER="$(stat -f%Su /dev/console || true)"

if [[ -z "${CONSOLE_USER}" || "${CONSOLE_USER}" == "root" ]]; then
  exit 0
fi

if [[ -d "${APP_PATH}" ]]; then
  /usr/bin/su -l "${CONSOLE_USER}" -c "/usr/bin/open -a \"${APP_PATH}\"" || true
fi

exit 0
SH

chmod +x "$SHORTCUT_SCRIPTS_DIR/postinstall" "$LAUNCH_SCRIPTS_DIR/postinstall"

pkgbuild \
  --root "$WORK_DIR/payload_app" \
  --identifier "${IDENT_BASE}.app" \
  --version "$VERSION_TAG" \
  --install-location "/" \
  "$APP_COMPONENT_PKG" >/dev/null

pkgbuild \
  --root "$EMPTY_PAYLOAD_DIR" \
  --scripts "$SHORTCUT_SCRIPTS_DIR" \
  --identifier "${IDENT_BASE}.desktopshortcut" \
  --version "$VERSION_TAG" \
  --install-location "/" \
  "$SHORTCUT_COMPONENT_PKG" >/dev/null

pkgbuild \
  --root "$EMPTY_PAYLOAD_DIR" \
  --scripts "$LAUNCH_SCRIPTS_DIR" \
  --identifier "${IDENT_BASE}.launchafterinstall" \
  --version "$VERSION_TAG" \
  --install-location "/" \
  "$LAUNCH_COMPONENT_PKG" >/dev/null

cat > "$DIST_XML" <<XML
<?xml version="1.0" encoding="utf-8"?>
<installer-gui-script minSpecVersion="2">
  <title>AJANA Ember Duel</title>
  <organization>${IDENT_BASE}</organization>
  <welcome file="welcome.html"/>
  <readme file="readme.html"/>
  <license file="license.txt"/>
  <conclusion file="conclusion.html"/>
  <options customize="always" require-scripts="false" rootVolumeOnly="true"/>
  <choices-outline>
    <line choice="choice.app"/>
    <line choice="choice.shortcut"/>
    <line choice="choice.launch"/>
  </choices-outline>

  <choice id="choice.app" title="Installer AJANA Ember Duel" description="Application principale" start_selected="true" enabled="false">
    <pkg-ref id="${IDENT_BASE}.app"/>
  </choice>

  <choice id="choice.shortcut" title="Creer un alias sur le Bureau" description="Ajoute un alias sur le bureau de l'utilisateur connecte" start_selected="true">
    <pkg-ref id="${IDENT_BASE}.desktopshortcut"/>
  </choice>

  <choice id="choice.launch" title="Lancer le jeu apres installation" description="Ouvre le jeu a la fin de l'installation" start_selected="false">
    <pkg-ref id="${IDENT_BASE}.launchafterinstall"/>
  </choice>

  <pkg-ref id="${IDENT_BASE}.app" version="${VERSION_TAG}" onConclusion="none">app.pkg</pkg-ref>
  <pkg-ref id="${IDENT_BASE}.desktopshortcut" version="${VERSION_TAG}" onConclusion="none">desktop_shortcut.pkg</pkg-ref>
  <pkg-ref id="${IDENT_BASE}.launchafterinstall" version="${VERSION_TAG}" onConclusion="none">launch_after_install.pkg</pkg-ref>
</installer-gui-script>
XML

rm -f "$OUTPUT_PKG"

if [[ -n "$MAC_INSTALLER_SIGN_IDENTITY" ]]; then
  productbuild \
    --distribution "$DIST_XML" \
    --resources "$RES_DIR" \
    --package-path "$PKG_DIR" \
    --sign "$MAC_INSTALLER_SIGN_IDENTITY" \
    "$OUTPUT_PKG"
else
  productbuild \
    --distribution "$DIST_XML" \
    --resources "$RES_DIR" \
    --package-path "$PKG_DIR" \
    "$OUTPUT_PKG"
fi

if [[ -n "$MAC_NOTARY_PROFILE" ]]; then
  if ! xcrun --find notarytool >/dev/null 2>&1; then
    echo "Erreur: notarytool introuvable. Installe les outils Xcode."
    exit 1
  fi
  echo "Notarisation package avec profil keychain: $MAC_NOTARY_PROFILE"
  xcrun notarytool submit "$OUTPUT_PKG" --keychain-profile "$MAC_NOTARY_PROFILE" --wait
  xcrun stapler staple "$OUTPUT_PKG"
  xcrun stapler validate "$OUTPUT_PKG"
fi

if [[ "$KEEP_INSTALLER_WORK" != "1" ]]; then
  rm -rf "$WORK_DIR"
fi

echo ""
echo "Installateur macOS genere:"
echo "PKG: $OUTPUT_PKG"
if [[ -z "$MAC_INSTALLER_SIGN_IDENTITY" ]]; then
  echo "Attention: package non signe (Gatekeeper peut le bloquer)."
fi
