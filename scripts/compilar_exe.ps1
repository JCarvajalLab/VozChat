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

$iscc = @(
    "C:\Program Files (x86)\Inno Setup 6\ISCC.exe",
    "C:\Program Files\Inno Setup 6\ISCC.exe",
    "$env:LOCALAPPDATA\Programs\Inno Setup 6\ISCC.exe"
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if ($iscc) {
    & $iscc "scripts\vozchat.iss"
    if ($LASTEXITCODE -ne 0) {
        throw "Inno Setup falló con código $LASTEXITCODE"
    }
    Write-Host "Instalador listo: dist\VozChat-Setup.exe" -ForegroundColor Green
} else {
    Write-Host "Inno Setup 6 no detectado; se omitió dist\VozChat-Setup.exe" -ForegroundColor Yellow
}
