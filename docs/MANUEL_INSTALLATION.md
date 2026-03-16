# Manuel d'installation - AJANA Ember Duel

## 1. Prerequis

- macOS ou Windows
- Python `3.11.x` (recommande)
- `pip` et environnement virtuel

## 2. Installation depuis le code source

### 2.1 Recuperer le projet

```bash
git clone <URL_DU_REPO>
cd PyCharmMiscProject
```

### 2.2 Setup rapide macOS (1 commande)

Depuis la racine du projet:

```bash
bash scripts/setup_macos.sh
```

Ce script:

- cree `.venv` si absent
- met `pip` a jour
- installe `requirements.txt`

### 2.3 Creer et activer l'environnement virtuel

#### macOS

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

#### Windows (PowerShell)

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2.4 Installer les dependances

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 2.5 Lancer le jeu

```bash
python main.py
```

## 3. Installation via setup macOS (assistant)

Le setup type assistant (avec ecrans, licence et options) est genere ici:

- `dist/AJANAEmberDuel-Installer-<version>.pkg`

### 3.1 Construire le setup .pkg

Depuis la racine du projet:

```bash
bash scripts/build_macos_setup.sh
```

### 3.2 Installer depuis le bureau

1. Copier le `.pkg` sur le Bureau
2. Double-cliquer le package
3. Suivre l'assistant (comme un setup classique)
4. Choisir les options proposees:
   - alias Bureau (optionnel)
   - lancement auto apres installation (optionnel)
5. L'application est installee dans `Applications`

### 3.3 Signature developpeur (optionnel)

Pour un setup distribue au public (eviter blocage Gatekeeper), signer l'app + le package:

```bash
MAC_APP_SIGN_IDENTITY="Developer ID Application: NOM (TEAMID)" \
MAC_INSTALLER_SIGN_IDENTITY="Developer ID Installer: NOM (TEAMID)" \
bash scripts/build_macos_setup.sh
```

Notarisation (optionnel mais recommande):

```bash
MAC_APP_SIGN_IDENTITY="Developer ID Application: NOM (TEAMID)" \
MAC_INSTALLER_SIGN_IDENTITY="Developer ID Installer: NOM (TEAMID)" \
MAC_NOTARY_PROFILE="notary-profile" \
bash scripts/build_macos_setup.sh
```

### 3.4 Build release sans manip utilisateur final

Objectif:

- l'utilisateur telecharge le `.pkg`
- il double-clique
- il installe sans commandes Terminal

One-time (dev):

```bash
bash scripts/setup_notary_profile.sh AJANA_NOTARY
```

Build release:

```bash
bash scripts/build_macos_release_installer.sh
```

Le script:

- force signature app + installer
- force notarisation
- verifie Gatekeeper avant de livrer le `.pkg`

## 4. Installation via executable macOS (portable)

L'executable est genere dans `dist/AJANAEmberDuel/`.

### 4.1 Construire l'executable

Depuis la racine du projet:

```bash
bash scripts/build_macos_executable.sh
```

### 4.2 Lancer l'executable

```bash
./dist/AJANAEmberDuel/AJANAEmberDuel
```

## 5. Emplacement des donnees utilisateur

En mode executable, la base SQLite est stockee ici:

`~/Library/Application Support/AJANA_Ember_Duel/ajana_ember_duel.db`

Les profils, personnalisations et historiques de parties sont conserves dans ce fichier.

## 6. Installation via executable Windows

L'executable est genere dans `dist\AJANAEmberDuel\`.

### 6.1 Construire l'executable sur Windows

Depuis la racine du projet:

```bat
scripts\build_windows_executable.bat
```

### 6.2 Lancer l'executable

```bat
dist\AJANAEmberDuel\AJANAEmberDuel.exe
```

### 6.3 Emplacement des donnees utilisateur (Windows)

En mode executable Windows, la base SQLite est stockee ici:

`%USERPROFILE%\AppData\Local\AJANA_Ember_Duel\ajana_ember_duel.db`

### 6.4 Setup Windows (assistant complet)

Installateur type wizard (style jeu PC):

- ecran d'accueil
- licence
- choix dossier
- creation raccourci Bureau
- desinstallation propre

Depuis la racine du projet (sur Windows):

```bat
scripts\build_windows_setup.bat
```

Output:

- `dist\installer\AJANAEmberDuel-Setup-<version>.exe`

## 7. Build Windows automatique via GitHub Actions

Workflow fourni:

- `.github/workflows/build-windows-exe.yml`

Utilisation:

1. Push sur GitHub
2. Ouvrir l'onglet **Actions**
3. Lancer **Build Windows EXE** (ou attendre le build auto)
4. Telecharger l'artifact `AJANAEmberDuel-windows-setup`
5. Distribuer le fichier `AJANAEmberDuel-Setup-<version>.exe`

## 8. Structure d'assets attendue

Le build inclut automatiquement:

- `assets/sprites/`
- `assets/branding/`
- sous-dossiers `character`, `portals`, `match`

Exemples de fichiers utiles:

- `assets/sprites/portals/mode_portal_ia.png`
- `assets/sprites/match/background_ember.png`
- `assets/sprites/match/background_obsidian.png`
- `assets/branding/logo.png`

Guide logo:

- `docs/LOGO_GUIDE.md`

## 9. Depannage rapide

- Ecran noir au lancement:
  - verifier que les assets sont presents dans `dist/AJANAEmberDuel/_internal/assets/`.
- Erreur Python/Pygame:
  - verifier la version de Python `3.11`.
- Le setup Windows ne se genere pas:
  - verifier que Inno Setup 6 est installe
  - verifier la presence de `ISCC.exe`
  - commande: `scripts\build_windows_setup.bat`
- Le jeu ne sauvegarde pas:
  - verifier les droits d'ecriture sur `~/Library/Application Support/AJANA_Ember_Duel/`.
  - sous Windows: verifier les droits sur `%USERPROFILE%\AppData\Local\AJANA_Ember_Duel\`.
- Le `.pkg` refuse de s'ouvrir sur macOS:
  - cause probable: package non signe
  - solution locale:
  - `xattr -dr com.apple.quarantine dist/AJANAEmberDuel-Installer-<version>.pkg`
  - puis clic droit sur le `.pkg` > `Ouvrir`
- Le build mac echoue avec `Permission denied` sur `dist/`:
  - des fichiers appartiennent a `root` (ancien build lance avec sudo)
  - reparer:
  - `sudo chown -R $(id -un):staff build dist`
