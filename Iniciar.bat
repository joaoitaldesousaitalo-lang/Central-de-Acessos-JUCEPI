@echo off
setlocal
cd /d "%~dp0"
title Central JUCEPI - Etapa 12
echo Verificando Python e arquivos da Central...
set "PYRUN="
where py >nul 2>&1
if not errorlevel 1 (
    py -3 -B -c "import sys; sys.exit(sys.version_info < (3,11))" >nul 2>&1
    if not errorlevel 1 set "PYRUN=py -3"
)
if not defined PYRUN (
    where python >nul 2>&1
    if not errorlevel 1 (
        python -B -c "import sys; sys.exit(sys.version_info < (3,11))" >nul 2>&1
        if not errorlevel 1 set "PYRUN=python"
    )
)
if not defined PYRUN (
    echo Instale o Python 3.11 ou superior com SQLite e habilite o comando py ou python.
    goto erro
)
for %%F in (app.py agenda.py indicadores.py backups.py validacao.py central.html central.css central.js indicadores.js indicadores.css) do (
    if not exist "%%F" (
        echo Arquivo ausente: %%F. Confira a pasta da instalacao.
        goto erro
    )
)
%PYRUN% -B app.py --check
if errorlevel 1 (
    echo Falha na verificacao. Confira o Python, o SQLite e os arquivos da Central.
    goto erro
)
if /i "%~1"=="--check" exit /b 0
%PYRUN% -B app.py
if errorlevel 1 goto erro
exit /b 0
:erro
if /i not "%~1"=="--check" pause
exit /b 1
