@echo off
setlocal enabledelayedexpansion

cd /d "%~dp0\.."

set "APP_VERSION=%~1"
if "%APP_VERSION%"=="" set "APP_VERSION=0.1.0"

set "ISCC_PATH=%ISCC_PATH%"
if "%ISCC_PATH%"=="" (
  if exist "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" set "ISCC_PATH=C:\Program Files (x86)\Inno Setup 6\ISCC.exe"
)
if "%ISCC_PATH%"=="" (
  if exist "C:\Program Files\Inno Setup 6\ISCC.exe" set "ISCC_PATH=C:\Program Files\Inno Setup 6\ISCC.exe"
)

if not exist "%ISCC_PATH%" (
  echo Erreur: ISCC.exe introuvable.
  echo Installe Inno Setup 6 puis relance ce script.
  echo Ou definis ISCC_PATH vers le chemin complet de ISCC.exe.
  exit /b 1
)

call scripts\build_windows_executable.bat
if errorlevel 1 exit /b 1

if not exist "dist\installer" mkdir "dist\installer"

"%ISCC_PATH%" ^
  /DMyAppVersion=%APP_VERSION% ^
  /O"dist\installer" ^
  "installer\windows\AJANAEmberDuel.iss"

if errorlevel 1 exit /b 1

echo.
echo Setup Windows genere:
echo %cd%\dist\installer\AJANAEmberDuel-Setup-%APP_VERSION%.exe

endlocal
