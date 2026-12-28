# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ["vozchat/__main__.py"],
    pathex=["."],
    binaries=[],
    datas=[
        ("vozchat/web", "vozchat/web"),
        ("vozchat/tts/_qwen_worker.py", "vozchat/tts"),
        ("vozchat/audio/_whisper_worker.py", "vozchat/audio"),
        ("instalar_qwen.bat", "."),
        ("instalar_dictado.bat", "."),
    ],
    hiddenimports=[
        "uvicorn.logging",
        "uvicorn.loops.auto",
        "uvicorn.protocols.http.auto",
        "uvicorn.lifespan.on",
        "clr_loader",
        "pythonnet",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="VozChat",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    icon="vozchat/assets/vozchat.ico",
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
