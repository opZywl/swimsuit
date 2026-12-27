@echo off
setlocal EnableExtensions EnableDelayedExpansion
set "SWIMSUIT_LINE=!cmdcmdline!"
set "ALONE="
if not "!SWIMSUIT_LINE:%~nx0=!"=="!SWIMSUIT_LINE!" set "ALONE=1"
setlocal DisableDelayedExpansion
chcp 65001 >nul
title Swimsuit

set "ROOT=%~dp0"
set "VENV=%ROOT%.venv"
set "PY=%VENV%\Scripts\python.exe"
set "CODE=1"
set "PYTHONUTF8=1"
set "PYTHONDONTWRITEBYTECODE=1"

echo.
echo   SWIMSUIT
echo   Areia, fios e letras por cima de qualquer vídeo.
echo.

call :environment || goto end
call :packages || goto end

"%PY%" "%ROOT%swimsuit.py" --open %*
set "CODE=%ERRORLEVEL%"
goto end

:environment
if not exist "%PY%" goto create
if exist "%VENV%\installed.txt" (
  "%PY%" -c "import sys" >nul 2>nul && exit /b 0
) else (
  "%PY%" -m pip --version >nul 2>nul && exit /b 0
)
echo   O ambiente da pasta .venv está incompleto. Vou criar outro.
rmdir /s /q "%VENV%"

:create
set "SYSTEM="
for %%P in ("py -3" "python" "python3") do if not defined SYSTEM (
  %%~P -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>nul && set "SYSTEM=%%~P"
)
if not defined SYSTEM (
  echo   [ERRO] Falta o Python 3.10 ou mais novo.
  echo   Baixe em https://www.python.org/downloads/ e marque "Add python.exe to PATH".
  echo   Depois rode este arquivo de novo.
  exit /b 1
)
echo   Preparando o ambiente. Isto só acontece na primeira vez.
%SYSTEM% -m venv "%VENV%"
if errorlevel 1 (
  echo   [ERRO] Não consegui criar a pasta .venv em "%ROOT%".
  exit /b 1
)
exit /b 0

:packages
fc /b "%ROOT%requirements.txt" "%VENV%\installed.txt" >nul 2>nul && exit /b 0
echo   Instalando os pacotes...
"%PY%" -m pip install --disable-pip-version-check --quiet -r "%ROOT%requirements.txt"
if errorlevel 1 (
  echo   [ERRO] Não consegui instalar os pacotes. Confira a internet e rode de novo.
  exit /b 1
)
copy /y "%ROOT%requirements.txt" "%VENV%\installed.txt" >nul
echo   Tudo instalado.
echo.
exit /b 0

:end
echo.
pause
if defined ALONE exit %CODE%
exit /b %CODE%
