$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

.\.venv\Scripts\pyinstaller.exe --noconfirm --clean VozChat.spec
if ($LASTEXITCODE -ne 0) {
    throw "PyInstaller falló con código $LASTEXITCODE"
}

if (Test-Path "dist\VozChat.exe") {
    Copy-Item "instalar_qwen.bat" "dist\instalar_qwen.bat" -Force
    Write-Host "Compilación lista: dist\VozChat.exe" -ForegroundColor Green
} else {
    Write-Error "No se generó dist\VozChat.exe"
}
