@echo off
setlocal
cd /d "%~dp0"
echo ============================================================
echo  VozChat — Instalador opcional de Voces Personalizadas (RVC)
echo ============================================================
echo.
echo  Todo se instalara dentro de esta misma carpeta:
echo    %~dp0.venv-rvc
echo.
echo  Tamano aproximado: ~2.5 GB de descarga (~4.5 GB en disco).
echo  Para desinstalarlo en el futuro, simplemente borra la carpeta .venv-rvc.
echo.
pause

where python >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Necesitas Python 3.11 instalado para configurar el entorno RVC opcional.
    pause
    exit /b 1
)

python -m venv .venv-rvc
".venv-rvc\Scripts\python.exe" -m pip install "pip==24.0" -q
".venv-rvc\Scripts\pip.exe" install torch torchaudio --index-url https://download.pytorch.org/whl/cu124
".venv-rvc\Scripts\pip.exe" install rvc-python --no-deps
".venv-rvc\Scripts\pip.exe" install av "faiss-cpu==1.7.3" ffmpeg-python loguru "numpy<=1.23.5" "omegaconf>=2.3.0" "hydra-core>=1.3.2" praat-parselmouth pyworld soundfile torchcrepe sacrebleu bitarray

echo.
echo Descargando fairseq compatible con Python 3.11...
powershell -Command "Invoke-WebRequest -Uri 'https://github.com/One-sixth/fairseq/archive/main.zip' -OutFile '.venv-rvc\fairseq.zip'; Expand-Archive -Path '.venv-rvc\fairseq.zip' -DestinationPath '.venv-rvc\fs_tmp' -Force; Copy-Item -Recurse -Force '.venv-rvc\fs_tmp\fairseq-main\fairseq' '.venv-rvc\Lib\site-packages\fairseq'; Remove-Item -Recurse -Force '.venv-rvc\fs_tmp', '.venv-rvc\fairseq.zip'"

echo.
echo [OK] Soporte RVC instalado en: %~dp0.venv-rvc
echo Reinicia VozChat y pulsa "Revisar de nuevo" en la pestana Estado.
pause
