@echo off
setlocal
cd /d "%~dp0"
echo ============================================================
echo  VozChat — Instalador opcional de Clonacion de Voz (Qwen3)
echo ============================================================
echo.
echo  Todo se instalara dentro de esta misma carpeta:
echo    %~dp0.venv-qwen
echo.
echo  Tamano aproximado: ~3.5 GB de descarga (~7 GB en disco con modelo).
echo  Para desinstalarlo en el futuro, simplemente borra la carpeta .venv-qwen.
echo.
pause

where python >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Necesitas Python 3.11 instalado para configurar el entorno Qwen3-TTS.
    pause
    exit /b 1
)

python -m venv .venv-qwen
".venv-qwen\Scripts\python.exe" -m pip install --upgrade pip -q
".venv-qwen\Scripts\pip.exe" install torch==2.6.0 torchaudio==2.6.0 --extra-index-url https://download.pytorch.org/whl/cu124
".venv-qwen\Scripts\pip.exe" install faster-qwen3-tts "transformers==5.15.1" soundfile

echo.
echo [OK] Soporte Qwen3-TTS (rapido con CUDA Graphs) instalado en: %~dp0.venv-qwen
echo Reinicia VozChat y pulsa "Revisar de nuevo" en la pestana Estado.
pause
