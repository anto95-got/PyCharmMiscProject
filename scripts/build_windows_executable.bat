@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0\.."

if not exist ".venv\Scripts\python.exe" (
  echo Erreur: environnement virtuel introuvable (.venv^).
  echo Cree-le d'abord avec:
  echo   py -3.11 -m venv .venv
  exit /b 1
)

".venv\Scripts\python.exe" -m pip install --upgrade pip pyinstaller

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

".venv\Scripts\pyinstaller.exe" ^
  --noconfirm ^
  --clean ^
  --windowed ^
  --onedir ^
  --name AJANAEmberDuel ^
  --add-data "assets;assets" ^
  main.py

echo.
echo Build termine.
echo Executable: %cd%\dist\AJANAEmberDuel\AJANAEmberDuel.exe

endlocal
