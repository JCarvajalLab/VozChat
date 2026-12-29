@echo off
setlocal
cd /d "%~dp0"

set "MODO_AUTO=0"
set "PASO=ALL"
if /I "%~1"=="--auto" set "MODO_AUTO=1"
if /I "%~1"=="--paso1" (
    set "MODO_AUTO=1"
    set "PASO=1"
)
if /I "%~1"=="--paso2" (
    set "MODO_AUTO=1"
    set "PASO=2"
)
if /I "%~1"=="--paso3" (
    set "MODO_AUTO=1"
    set "PASO=3"
)

if "%MODO_AUTO%"=="1" goto :sin_banner
echo ============================================================
echo  VozChat - Instalador opcional de Clonacion de Voz - Qwen3
echo ============================================================
echo.
echo  Todo se instalara dentro de esta misma carpeta:
echo    %~dp0.venv-qwen
echo.
echo  Tamano aproximado: ~3.5 GB de descarga - ~7 GB en disco.
echo  Para desinstalarlo luego, usa la pestana Estado o el desinstalador.
echo.
pause

:sin_banner
if /I "%PASO%"=="1" goto :paso1
if /I "%PASO%"=="2" goto :paso2
if /I "%PASO%"=="3" goto :paso3

:all
call :do_paso1
if errorlevel 1 goto :fin_error
call :do_paso2
if errorlevel 1 goto :fin_error
call :do_paso3
if errorlevel 1 goto :fin_error
goto :ok

:paso1
call :do_paso1
if errorlevel 1 goto :fin_error
exit /b 0

:paso2
call :do_paso2
if errorlevel 1 goto :fin_error
exit /b 0

:paso3
call :do_paso3
if errorlevel 1 goto :fin_error
exit /b 0

:do_paso1
if exist ".venv-qwen\Scripts\python.exe" (
    echo [Qwen3 1/3] Entorno .venv-qwen ya existe.
    exit /b 0
)
if exist ".tools\uv.exe" goto :paso1_uv
python -c "import sys, venv" >nul 2>&1
if not errorlevel 1 goto :paso1_syspy
echo [Qwen3 1/3] Descargando gestor portatil uv...
if not exist ".tools" mkdir ".tools"
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip' -OutFile '.tools\uv.zip'; Expand-Archive -Path '.tools\uv.zip' -DestinationPath '.tools' -Force; Remove-Item '.tools\uv.zip' -Force"
if not exist ".tools\uv.exe" (
    echo [ERROR] No se pudo obtener Python 3.11 ni descargar uv.
    exit /b 1
)
:paso1_uv
echo [Qwen3 1/3] Creando entorno aislado Python 3.11 con uv...
".tools\uv.exe" venv --python 3.11 .venv-qwen --seed
if errorlevel 1 (
    echo [ERROR] No se pudo crear el entorno .venv-qwen.
    exit /b 1
)
exit /b 0

:paso1_syspy
echo [Qwen3 1/3] Creando entorno .venv-qwen con Python del sistema...
python -m venv .venv-qwen
if errorlevel 1 (
    echo [ERROR] No se pudo crear el entorno .venv-qwen.
    exit /b 1
)
".venv-qwen\Scripts\python.exe" -m pip install --upgrade pip -q
exit /b 0

:do_paso2
if not exist ".venv-qwen\Scripts\python.exe" (
    echo [ERROR] Falta .venv-qwen. Ejecuta paso 1 primero.
    exit /b 1
)
".venv-qwen\Scripts\python.exe" -c "import torch" >nul 2>&1
if not errorlevel 1 (
    echo [Qwen3 2/3] PyTorch ya esta instalado.
    exit /b 0
)
if exist ".tools\uv.exe" goto :paso2_uv
echo [Qwen3 2/3] Instalando PyTorch CUDA 12.4 con pip...
".venv-qwen\Scripts\pip.exe" install torch==2.6.0 torchaudio==2.6.0 --extra-index-url https://download.pytorch.org/whl/cu124
if errorlevel 1 (
    echo [ERROR] Fallo la descarga de PyTorch CUDA.
    exit /b 1
)
exit /b 0

:paso2_uv
echo [Qwen3 2/3] Instalando PyTorch CUDA 12.4 con uv...
".tools\uv.exe" pip install --python ".venv-qwen\Scripts\python.exe" torch==2.6.0 torchaudio==2.6.0 --extra-index-url https://download.pytorch.org/whl/cu124
if errorlevel 1 (
    echo [ERROR] Fallo la descarga de PyTorch CUDA.
    exit /b 1
)
exit /b 0

:do_paso3
if not exist ".venv-qwen\Scripts\python.exe" (
    echo [ERROR] Falta .venv-qwen. Ejecuta paso 1 primero.
    exit /b 1
)
if exist ".tools\uv.exe" goto :paso3_uv
echo [Qwen3 3/3] Instalando faster-qwen3-tts con pip...
".venv-qwen\Scripts\pip.exe" install faster-qwen3-tts "transformers==5.15.1" soundfile
if errorlevel 1 (
    echo [ERROR] Fallo la instalacion de faster-qwen3-tts.
    exit /b 1
)
exit /b 0

:paso3_uv
echo [Qwen3 3/3] Instalando faster-qwen3-tts con uv...
".tools\uv.exe" pip install --python ".venv-qwen\Scripts\python.exe" faster-qwen3-tts "transformers==5.15.1" soundfile
if errorlevel 1 (
    echo [ERROR] Fallo la instalacion de faster-qwen3-tts.
    exit /b 1
)
exit /b 0

:ok
echo.
echo [OK] Soporte Qwen3-TTS instalado en: %~dp0.venv-qwen
echo Reinicia VozChat y pulsa "Revisar de nuevo" en la pestana Estado.
if "%MODO_AUTO%"=="0" pause
exit /b 0

:fin_error
if "%MODO_AUTO%"=="0" pause
exit /b 1
