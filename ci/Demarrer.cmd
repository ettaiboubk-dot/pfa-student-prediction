@echo off
setlocal
cd /d "%~dp0" || exit /b 1
docker info >nul 2>&1
if errorlevel 1 (
 echo Demarrer Docker Desktop puis relancer ce fichier.
 pause
 exit /b 1
)
docker compose -f compose.yaml up -d --build
if errorlevel 1 (
 echo Echec du demarrage. Verifier le reseau et la memoire Docker.
 pause
 exit /b 1
)
docker compose -f compose.yaml ps
echo Attendre le demarrage puis ouvrir Jenkins sur http://127.0.0.1:18081
echo SonarQube sur http://127.0.0.1:19000
echo Garder les codes de connexion prives.
pause
