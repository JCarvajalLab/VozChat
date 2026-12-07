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
".venv-qwen\Scripts\pip.exe" install -U qwen-tts soundfile

echo.
echo Intentando instalar FlashAttention 2 (acelerador opcional para NVIDIA RTX)...
".venv-qwen\Scripts\python.exe" -c "from huggingface_hub import hf_hub_download; print(hf_hub_download('lldacing/flash-attention-windows-wheel', 'flash_attn-2.7.4+cu124torch2.6.0cxx11abiFALSE-cp311-cp311-win_amd64.whl'))" > "%TEMP%\fa_whl.txt" 2>nul
set /p FA_WHL=<"%TEMP%\fa_whl.txt"
del "%TEMP%\fa_whl.txt" 2>nul
if defined FA_WHL (
    ".venv-qwen\Scripts\pip.exe" install "%FA_WHL%"
) else (
    echo [AVISO] No se pudo descargar flash-attn; se usara PyTorch SDPA estandar.
)

echo.
echo [OK] Soporte Qwen3-TTS instalado en: %~dp0.venv-qwen
echo Reinicia VozChat y pulsa "Revisar de nuevo" en la pestana Estado.
pause
