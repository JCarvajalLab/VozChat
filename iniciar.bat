@echo off
cd /d "%~dp0"
if exist "VozChat.exe" (
    start "" "VozChat.exe"
    exit /b 0
)
if exist ".venv\Scripts\pythonw.exe" (
    start "" ".venv\Scripts\pythonw.exe" -m vozchat
    exit /b 0
)
python -m vozchat
