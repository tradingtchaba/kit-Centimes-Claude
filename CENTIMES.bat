@echo off
title Centimes
cd /d "%~dp0"
set "PY="
py -3 --version >nul 2>nul && set "PY=py -3"
if not defined PY python --version >nul 2>nul && set "PY=python"
if not defined PY (
  echo.
  echo   Python n'est pas installe. Le detail est dans README.md, partie 1.
  echo.
  pause
  exit /b
)
echo.
echo   Argent FICTIF, vrais prix. Aucun ordre reel n'est passe.
echo   Dans une minute, ouvre terminal.html (dans ce dossier) avec ton navigateur.
echo   Pour arreter : ferme cette fenetre.
echo.
%PY% -X utf8 outils/centimes.py veille 0
pause
