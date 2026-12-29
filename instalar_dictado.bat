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
echo  VozChat - Instalador de Dictado por voz - faster-whisper
echo ============================================================
echo.
echo  Todo se instalara dentro de esta misma carpeta:
echo    %~dp0.venv-whisper
echo.
echo  Tamano aproximado: ~300 MB - modelo small int8 en CPU.
echo  Se requiere conexion a internet para la descarga inicial.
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
if exist ".venv-whisper\Scripts\python.exe" (
    echo [Dictado 1/3] Entorno .venv-whisper ya existe.
    exit /b 0
)
if exist ".tools\uv.exe" goto :paso1_uv
python -c "import sys, venv" >nul 2>&1
if not errorlevel 1 goto :paso1_syspy
echo [Dictado 1/3] Descargando gestor portatil uv...
if not exist ".tools" mkdir ".tools"
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-WebRequest -Uri 'https://github.com/astral-sh/uv/releases/latest/download/uv-x86_64-pc-windows-msvc.zip' -OutFile '.tools\uv.zip'; Expand-Archive -Path '.tools\uv.zip' -DestinationPath '.tools' -Force; Remove-Item '.tools\uv.zip' -Force"
if not exist ".tools\uv.exe" (
    echo [ERROR] No se pudo obtener Python 3.11 ni descargar uv.
    exit /b 1
)
:paso1_uv
echo [Dictado 1/3] Creando entorno Python 3.11 aislado con uv...
".tools\uv.exe" venv --python 3.11 .venv-whisper --seed
if errorlevel 1 (
    echo [ERROR] No se pudo crear el entorno .venv-whisper.
    exit /b 1
)
exit /b 0

:paso1_syspy
echo [Dictado 1/3] Creando entorno .venv-whisper con Python del sistema...
python -m venv .venv-whisper
if errorlevel 1 (
    echo [ERROR] No se pudo crear el entorno .venv-whisper.
    exit /b 1
)
exit /b 0

:do_paso2
if not exist ".venv-whisper\Scripts\python.exe" (
    echo [ERROR] Falta .venv-whisper. Ejecuta paso 1 primero.
    exit /b 1
)
".venv-whisper\Scripts\python.exe" -c "import faster_whisper" >nul 2>&1
if not errorlevel 1 (
    echo [Dictado 2/3] faster-whisper ya esta instalado.
    exit /b 0
)
if exist ".tools\uv.exe" goto :paso2_uv
echo [Dictado 2/3] Instalando faster-whisper con pip...
".venv-whisper\Scripts\python.exe" -m pip install --upgrade pip -q
".venv-whisper\Scripts\pip.exe" install faster-whisper
if errorlevel 1 (
    echo [ERROR] Fallo la instalacion de faster-whisper.
    exit /b 1
)
exit /b 0

:paso2_uv
echo [Dictado 2/3] Instalando faster-whisper con uv...
".tools\uv.exe" pip install --python ".venv-whisper\Scripts\python.exe" faster-whisper
if errorlevel 1 (
    echo [ERROR] Fallo la instalacion de faster-whisper.
    exit /b 1
)
exit /b 0

:do_paso3
if not exist ".venv-whisper\Scripts\python.exe" (
    echo [ERROR] Falta .venv-whisper. Ejecuta paso 1 primero.
    exit /b 1
)
echo [Dictado 3/3] Pre-descargando modelo Whisper small int8...
".venv-whisper\Scripts\python.exe" -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')"
if errorlevel 1 (
    echo [ERROR] Fallo la descarga del modelo Whisper small.
    exit /b 1
)
exit /b 0

:ok
echo.
echo [OK] Dictado por voz instalado en: %~dp0.venv-whisper
if "%MODO_AUTO%"=="0" pause
exit /b 0

:fin_error
if "%MODO_AUTO%"=="0" pause
exit /b 1
