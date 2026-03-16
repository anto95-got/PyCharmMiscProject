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

### 2.2 Creer et activer l'environnement virtuel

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

### 2.3 Installer les dependances

```bash
python -m pip install --upgrade pip
python -m pip install pygame
```

### 2.4 Lancer le jeu

```bash
python main.py
```

## 3. Installation via executable macOS

L'executable est genere dans `dist/AJANAEmberDuel/`.

### 3.1 Construire l'executable

Depuis la racine du projet:

```bash
bash scripts/build_macos_executable.sh
```

### 3.2 Lancer l'executable

```bash
./dist/AJANAEmberDuel/AJANAEmberDuel
```

## 4. Emplacement des donnees utilisateur

En mode executable, la base SQLite est stockee ici:

`~/Library/Application Support/AJANA_Ember_Duel/ajana_ember_duel.db`

Les profils, personnalisations et historiques de parties sont conserves dans ce fichier.

## 5. Installation via executable Windows

L'executable est genere dans `dist\AJANAEmberDuel\`.

### 5.1 Construire l'executable sur Windows

Depuis la racine du projet:

```bat
scripts\build_windows_executable.bat
```

### 5.2 Lancer l'executable

```bat
dist\AJANAEmberDuel\AJANAEmberDuel.exe
```

### 5.3 Emplacement des donnees utilisateur (Windows)

En mode executable Windows, la base SQLite est stockee ici:

`%USERPROFILE%\AppData\Local\AJANA_Ember_Duel\ajana_ember_duel.db`

## 6. Build Windows automatique via GitHub Actions

Workflow fourni:

- `.github/workflows/build-windows-exe.yml`

Utilisation:

1. Push sur GitHub
2. Ouvrir l'onglet **Actions**
3. Lancer **Build Windows EXE** (ou attendre le build auto)
4. Telecharger l'artifact `AJANAEmberDuel-windows`

## 7. Structure d'assets attendue

Le build inclut automatiquement:

- `assets/sprites/`
- sous-dossiers `character`, `portals`, `match`

Exemples de fichiers utiles:

- `assets/sprites/portals/mode_portal_ia.png`
- `assets/sprites/match/background_ember.png`
- `assets/sprites/match/background_obsidian.png`

## 8. Depannage rapide

- Ecran noir au lancement:
  - verifier que les assets sont presents dans `dist/AJANAEmberDuel/_internal/assets/`.
- Erreur Python/Pygame:
  - verifier la version de Python `3.11`.
- Le jeu ne sauvegarde pas:
  - verifier les droits d'ecriture sur `~/Library/Application Support/AJANA_Ember_Duel/`.
  - sous Windows: verifier les droits sur `%USERPROFILE%\AppData\Local\AJANA_Ember_Duel\`.
