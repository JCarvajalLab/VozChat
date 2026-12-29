@echo off
setlocal
cd /d "%~dp0"

set "MODO_AUTO=0"
if /I "%~1"=="--auto" set "MODO_AUTO=1"

echo ============================================================
echo  VozChat - Instalador de Dictado por voz (faster-whisper)
echo ============================================================
echo.
echo  Todo se instalara dentro de esta misma carpeta:
echo    %~dp0.venv-whisper
echo.
echo  Tamano aproximado: ~300 MB (modelo small int8 en CPU).
echo  Se requiere conexion a internet para la descarga inicial.
echo.

if exist ".venv-whisper\Scripts\python.exe" (
    ".venv-whisper\Scripts\python.exe" -c "import faster_whisper" >nul 2>&1
    if not errorlevel 1 (
        echo [OK] Dictado por voz ya esta instalado en: %~dp0.venv-whisper
        if "%MODO_AUTO%"=="0" pause
        exit /b 0
    )
)

if "%MODO_AUTO%"=="0" pause

if exist ".tools\uv.exe" (
    echo [1/3] Usando gestor portatil uv (Python 3.11 aislado)...
    goto :usar_uv
)

python -c "import sys, venv" >nul 2>&1
if not errorlevel 1 (
    echo [1/3] Usando Python del sistema...
    python -m venv .venv-whisper
    if errorlevel 1 goto :error_venv
    ".venv-whisper\Scripts\python.exe" -m pip install --upgrade pip -q
    ".venv-whisper\Scripts\pip.exe" install faster-whisper
    if errorlevel 1 goto :error_pip
    echo [3/3] Pre-descargando modelo Whisper small (CPU int8)...
    ".venv-whisper\Scripts\python.exe" -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')"
    if errorlevel 1 goto :error_model
    goto :ok
)

echo [1/3] Python no detectado en PATH. Descargando gestor portatil uv (Python 3.11)...
if not exist ".tools" mkdir ".tools"
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip' -OutFile '.tools\uv.zip'; Expand-Archive -Path '.tools\uv.zip' -DestinationPath '.tools' -Force; Remove-Item '.tools\uv.zip' -Force"
if not exist ".tools\uv.exe" goto :error_python

:usar_uv
echo [2/3] Creando entorno aislado Python 3.11 en .venv-whisper...
".tools\uv.exe" venv --python 3.11 .venv-whisper --seed
if errorlevel 1 goto :error_venv

echo [3/3] Instalando faster-whisper y modelo small (CPU int8)...
".tools\uv.exe" pip install --python ".venv-whisper\Scripts\python.exe" faster-whisper
if errorlevel 1 goto :error_pip
".venv-whisper\Scripts\python.exe" -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')"
if errorlevel 1 goto :error_model

:ok
echo.
echo [OK] Soporte de Dictado por voz (faster-whisper) instalado en: %~dp0.venv-whisper
if "%MODO_AUTO%"=="0" pause
exit /b 0

:error_python
echo [ERROR] No se pudo obtener Python 3.11 ni descargar uv.
if "%MODO_AUTO%"=="0" pause
exit /b 1

:error_venv
echo [ERROR] No se pudo crear el entorno .venv-whisper.
if "%MODO_AUTO%"=="0" pause
exit /b 1

:error_pip
echo [ERROR] Fallo la descarga/instalacion de faster-whisper.
if "%MODO_AUTO%"=="0" pause
exit /b 1

:error_model
echo [ERROR] Se instalo faster-whisper, pero fallo la descarga del modelo small.
if "%MODO_AUTO%"=="0" pause
exit /b 1
