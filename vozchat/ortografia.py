"""Corrector ortográfico nativo offline usando la API de Windows (ISpellChecker)."""

from __future__ import annotations

import ctypes
import sys
import threading

_CLSID_SPELLCHECKER_FACTORY = "{7AB36653-1796-484B-BDFA-E74F1DB7C1DC}"
_IID_ISPELLCHECKER_FACTORY = "{8E018A9D-2415-4677-BF08-794EA61F94BB}"
_RPC_E_CHANGED_MODE = -2147417850
_CORRECTIVE_ACTION_REPLACE = 3
_IDIOMAS_ES = ("es", "es-ES", "es-MX", "es-419")

_PALABRAS_IGNORADAS: frozenset[str] = frozenset(
    {
        "gg",
        "xd",
        "jaja",
        "jajaja",
        "jeje",
        "uwu",
        "ok",
        "bro",
        "pls",
        "afk",
        "lag",
        "fps",
        "discord",
        "vbcable",
        "rvc",
        "tts",
        "vozchat",
        "piper",
        "stream",
        "clip",
        "chat",
        "micro",
        "mic",
    }
)

_TLS = threading.local()

if sys.platform == "win32":
    import ctypes.wintypes as _w

    class _GUID(ctypes.Structure):
        _fields_ = [
            ("Data1", _w.DWORD),
            ("Data2", _w.WORD),
            ("Data3", _w.WORD),
            ("Data4", ctypes.c_ubyte * 8),
        ]

        @classmethod
        def from_str(cls, texto: str) -> _GUID:
            guid = cls()
            ctypes.windll.ole32.CLSIDFromString(texto, ctypes.byref(guid))
            return guid


def _vfunc(ptr: ctypes.c_void_p, idx: int, restype: object, *argtypes: object):
    vtbl = ctypes.cast(
        ctypes.cast(ptr, ctypes.POINTER(ctypes.c_void_p))[0],
        ctypes.POINTER(ctypes.c_void_p),
    )
    return ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)(vtbl[idx])


def _release(ptr: ctypes.c_void_p) -> None:
    if ptr and ptr.value:
        _vfunc(ptr, 2, ctypes.wintypes.ULONG)(ptr)


def _obtener_checker_windows() -> ctypes.c_void_p | None:
    """Inicializa y cachea por hilo el ISpellChecker en español de Windows."""
    if sys.platform != "win32":
        return None
    if getattr(_TLS, "inicializado", False):
        return getattr(_TLS, "checker", None)

    _TLS.inicializado = True
    _TLS.checker = None
    ole32 = ctypes.windll.ole32
    hr_co = ole32.CoInitializeEx(None, 2)
    if hr_co not in (0, 1, _RPC_E_CHANGED_MODE):
        return None

    factory = ctypes.c_void_p()
    clsid = _GUID.from_str(_CLSID_SPELLCHECKER_FACTORY)
    iid = _GUID.from_str(_IID_ISPELLCHECKER_FACTORY)
    if ole32.CoCreateInstance(
        ctypes.byref(clsid), None, 1, ctypes.byref(iid), ctypes.byref(factory)
    ) != 0:
        return None

    try:
        is_supported = _vfunc(
            factory, 4, ctypes.c_long, _w.LPCWSTR, ctypes.POINTER(_w.BOOL)
        )
        create_checker = _vfunc(
            factory, 5, ctypes.c_long, _w.LPCWSTR, ctypes.POINTER(ctypes.c_void_p)
        )
        for idioma in _IDIOMAS_ES:
            soportado = _w.BOOL()
            if is_supported(factory, idioma, ctypes.byref(soportado)) == 0 and soportado.value:
                checker = ctypes.c_void_p()
                if create_checker(factory, idioma, ctypes.byref(checker)) == 0 and checker.value:
                    _TLS.checker = checker
                    return checker
    finally:
        _release(factory)

    return None


def _primera_sugerencia(checker: ctypes.c_void_p, palabra: str) -> str | None:
    ole32 = ctypes.windll.ole32
    enum_s = ctypes.c_void_p()
    suggest_fn = _vfunc(
        checker, 5, ctypes.c_long, _w.LPCWSTR, ctypes.POINTER(ctypes.c_void_p)
    )
    if suggest_fn(checker, palabra, ctypes.byref(enum_s)) != 0 or not enum_s.value:
        return None
    try:
        next_str = _vfunc(
            enum_s,
            3,
            ctypes.c_long,
            _w.ULONG,
            ctypes.POINTER(ctypes.c_void_p),
            ctypes.POINTER(_w.ULONG),
        )
        s_ptr = ctypes.c_void_p()
        fetched = _w.ULONG()
        if (
            next_str(enum_s, 1, ctypes.byref(s_ptr), ctypes.byref(fetched)) == 0
            and fetched.value == 1
            and s_ptr.value
        ):
            try:
                return ctypes.wstring_at(s_ptr.value)
            finally:
                ole32.CoTaskMemFree(s_ptr)
    finally:
        _release(enum_s)
    return None


def sugerir_correcciones(texto: str, limite: int = 6) -> list[dict[str, object]]:
    """Devuelve sugerencias ortográficas nativas con rangos exactos para el texto."""
    if sys.platform != "win32" or not texto or not texto.strip():
        return []

    try:
        checker = _obtener_checker_windows()
        if checker is None or not checker.value:
            return []

        ole32 = ctypes.windll.ole32
        enum_err = ctypes.c_void_p()
        check_fn = _vfunc(
            checker, 4, ctypes.c_long, _w.LPCWSTR, ctypes.POINTER(ctypes.c_void_p)
        )
        if check_fn(checker, texto, ctypes.byref(enum_err)) != 0 or not enum_err.value:
            return []

        sugerencias: list[dict[str, object]] = []
        next_err = _vfunc(enum_err, 3, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))
        try:
            while len(sugerencias) < limite:
                err = ctypes.c_void_p()
                if next_err(enum_err, ctypes.byref(err)) != 0 or not err.value:
                    break
                try:
                    start = _w.ULONG()
                    length = _w.ULONG()
                    action = ctypes.c_int()
                    repl = ctypes.c_void_p()
                    _vfunc(err, 3, ctypes.c_long, ctypes.POINTER(_w.ULONG))(
                        err, ctypes.byref(start)
                    )
                    _vfunc(err, 4, ctypes.c_long, ctypes.POINTER(_w.ULONG))(
                        err, ctypes.byref(length)
                    )
                    _vfunc(err, 5, ctypes.c_long, ctypes.POINTER(ctypes.c_int))(
                        err, ctypes.byref(action)
                    )
                    _vfunc(err, 6, ctypes.c_long, ctypes.POINTER(ctypes.c_void_p))(
                        err, ctypes.byref(repl)
                    )

                    rep_str = ""
                    if repl.value:
                        try:
                            rep_str = ctypes.wstring_at(repl.value)
                        finally:
                            ole32.CoTaskMemFree(repl)

                    inicio = int(start.value)
                    fin = inicio + int(length.value)
                    original = texto[inicio:fin]
                    if (
                        len(original) < 3
                        or original.isupper()
                        or original.lower() in _PALABRAS_IGNORADAS
                    ):
                        continue

                    if action.value == _CORRECTIVE_ACTION_REPLACE and rep_str:
                        sug = rep_str
                    else:
                        sug = _primera_sugerencia(checker, original) or ""

                    if sug and sug != original:
                        sugerencias.append(
                            {
                                "original": original,
                                "sugerencia": sug,
                                "inicio": inicio,
                                "fin": fin,
                            }
                        )
                finally:
                    _release(err)
        finally:
            _release(enum_err)

        return sugerencias
    except Exception:  # noqa: BLE001
        return []
