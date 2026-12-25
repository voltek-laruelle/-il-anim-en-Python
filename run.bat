@echo off
chcp 65001 >nul
title Oeil
cd /d "%~dp0"

if not exist "oeil.py" (
    echo oeil.py est introuvable : place-le dans le meme dossier que ce fichier.
    pause
    exit /b 1
)

set "PY="
py -3 --version >nul 2>nul && set "PY=py -3"
if not defined PY python --version >nul 2>nul && set "PY=python"
if defined PY goto lancer

echo.
echo Desole, mais Python n'est pas installe.
set "REP="
set /p "REP=Voulez-vous qu'on l'installe pour vous ? (oui/non) : "
if /i "%REP%"=="oui" goto installer
if /i "%REP%"=="o" goto installer
echo.
echo D'accord, rien n'a ete installe.
pause
exit /b 0

:installer
where winget >nul 2>nul || goto manuel
echo.
echo Installation de Python en cours, patientez...
winget install -e --id Python.Python.3.14 --scope user --accept-package-agreements --accept-source-agreements
if errorlevel 1 goto manuel

set "EXE=%LocalAppData%\Programs\Python\Python314\python.exe"
if not exist "%EXE%" goto relancer
set PY="%EXE%"
goto lancer

:relancer
echo.
echo Python est installe. Fermez cette fenetre et relancez ce fichier.
pause
exit /b 0

:manuel
echo.
echo L'installation automatique n'a pas fonctionne.
echo Installez Python ici : https://www.python.org/downloads/
pause
exit /b 1

:lancer
mode con: cols=120 lines=40
%PY% oeil.py
if errorlevel 1 (
    echo.
    echo Une erreur est survenue pendant le lancement.
    pause
)