@echo off
setlocal
cd /d "%~dp0"

set "MODO_AUTO=0"
if /I "%~1"=="--auto" set "MODO_AUTO=1"

echo ============================================================
echo  VozChat - Instalador opcional de Clonacion de Voz (Qwen3)
echo ============================================================
echo.
echo  Todo se instalara dentro de esta misma carpeta:
echo    %~dp0.venv-qwen
echo.
echo  Tamano aproximado: ~3.5 GB de descarga (~7 GB en disco).
echo  Para desinstalarlo luego, usa la pestana Estado o el desinstalador.
echo.

if "%MODO_AUTO%"=="0" pause

python -c "import sys, venv" >nul 2>&1
if not errorlevel 1 (
    echo [1/4] Usando Python del sistema...
    python -m venv .venv-qwen
    if errorlevel 1 goto :error_venv
    ".venv-qwen\Scripts\python.exe" -m pip install --upgrade pip -q
    ".venv-qwen\Scripts\pip.exe" install torch==2.6.0 torchaudio==2.6.0 --extra-index-url https://download.pytorch.org/whl/cu124
    if errorlevel 1 goto :error_pip
    ".venv-qwen\Scripts\pip.exe" install faster-qwen3-tts "transformers==5.15.1" soundfile
    if errorlevel 1 goto :error_pip
    goto :ok
)

echo [1/4] Python no detectado en PATH. Descargando gestor portatil uv (Python 3.11)...
if not exist ".tools" mkdir ".tools"
if not exist ".tools\uv.exe" (
    powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip' -OutFile '.tools\uv.zip'; Expand-Archive -Path '.tools\uv.zip' -DestinationPath '.tools' -Force; Remove-Item '.tools\uv.zip' -Force"
)
if not exist ".tools\uv.exe" goto :error_python

echo [2/4] Creando entorno aislado Python 3.11 en .venv-qwen...
".tools\uv.exe" venv --python 3.11 .venv-qwen --seed
if errorlevel 1 goto :error_venv

echo [3/4] Instalando PyTorch CUDA 12.4...
".tools\uv.exe" pip install --python ".venv-qwen\Scripts\python.exe" torch==2.6.0 torchaudio==2.6.0 --extra-index-url https://download.pytorch.org/whl/cu124
if errorlevel 1 goto :error_pip

echo [4/4] Instalando faster-qwen3-tts...
".tools\uv.exe" pip install --python ".venv-qwen\Scripts\python.exe" faster-qwen3-tts "transformers==5.15.1" soundfile
if errorlevel 1 goto :error_pip

:ok
echo.
echo [OK] Soporte Qwen3-TTS (rapido con CUDA Graphs) instalado en: %~dp0.venv-qwen
echo Reinicia VozChat y pulsa "Revisar de nuevo" en la pestana Estado.
if "%MODO_AUTO%"=="0" pause
exit /b 0

:error_python
echo [ERROR] No se pudo obtener Python 3.11 ni descargar uv.
if "%MODO_AUTO%"=="0" pause
exit /b 1

:error_venv
echo [ERROR] No se pudo crear el entorno .venv-qwen.
if "%MODO_AUTO%"=="0" pause
exit /b 1

:error_pip
echo [ERROR] Fallo la descarga/instalacion de PyTorch o faster-qwen3-tts.
if "%MODO_AUTO%"=="0" pause
exit /b 1
