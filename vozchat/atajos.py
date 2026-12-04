"""Atajo global de teclado (Ctrl+Shift+Espacio) para enfocar VozChat en Windows."""

from __future__ import annotations

import ctypes
import ctypes.wintypes
import sys
import threading
from collections.abc import Callable

MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_NOREPEAT = 0x4000
VK_SPACE = 0x20
WM_HOTKEY = 0x0312
WM_QUIT = 0x0012
HOTKEY_ID = 1


class GestorAtajoGlobal:
    """Registra Ctrl+Shift+Espacio en Windows usando RegisterHotKey sin hooks invasivos."""

    def __init__(self, al_activar: Callable[[], None]) -> None:
        self._al_activar = al_activar
        self._hilo: threading.Thread | None = None
        self._thread_id: int | None = None
        self.activo = False

    def iniciar(self) -> bool:
        """Inicia la escucha del atajo global en segundo plano."""
        if sys.platform != "win32":
            return False
        if self._hilo is not None and self._hilo.is_alive():
            return self.activo

        listo = threading.Event()
        self._hilo = threading.Thread(
            target=self._bucle_win32,
            args=(listo,),
            daemon=True,
        )
        self._hilo.start()
        listo.wait(timeout=1.5)
        return self.activo

    def detener(self) -> None:
        """Detiene el hilo del atajo global de forma limpia."""
        if sys.platform == "win32" and self._thread_id is not None:
            try:
                ctypes.windll.user32.PostThreadMessageW(self._thread_id, WM_QUIT, 0, 0)
            except Exception:  # noqa: BLE001
                pass
        self.activo = False

    def _bucle_win32(self, listo: threading.Event) -> None:
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32
        self._thread_id = int(kernel32.GetCurrentThreadId())

        registrado = bool(
            user32.RegisterHotKey(
                None,
                HOTKEY_ID,
                MOD_CONTROL | MOD_SHIFT | MOD_NOREPEAT,
                VK_SPACE,
            )
        )
        self.activo = registrado
        listo.set()
        if not registrado:
            return

        msg = ctypes.wintypes.MSG()
        try:
            while user32.GetMessageW(ctypes.byref(msg), None, 0, 0) != 0:
                if msg.message == WM_HOTKEY and msg.wParam == HOTKEY_ID:
                    try:
                        self._al_activar()
                    except Exception:  # noqa: BLE001
                        pass
        finally:
            user32.UnregisterHotKey(None, HOTKEY_ID)
            self.activo = False
