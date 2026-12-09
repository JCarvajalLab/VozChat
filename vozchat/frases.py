"""Gestión de frases rápidas editables para VozChat."""

from __future__ import annotations

import json
from pathlib import Path

from vozchat.config import validar_texto

FRASES_POR_DEFECTO = [
    "Sí",
    "No",
    "Jajaja",
    "Esperen",
    "No puedo hablar, pero los escucho",
    "Ya vuelvo",
]
MAX_FRASES_RAPIDAS = 12


def cargar_frases_rapidas(ruta: Path) -> list[str]:
    """Carga frases rápidas desde JSON o devuelve las predeterminadas."""
    if not ruta.exists():
        return list(FRASES_POR_DEFECTO)
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        if not isinstance(datos, list):
            return list(FRASES_POR_DEFECTO)
        return sanitizar_frases(datos)
    except Exception:  # noqa: BLE001
        return list(FRASES_POR_DEFECTO)


def sanitizar_frases(frases: list[str]) -> list[str]:
    """Valida, limpia y deduplica la lista de frases rápidas."""
    resultado: list[str] = []
    vistas: set[str] = set()
    for frase in frases:
        if not isinstance(frase, str):
            continue
        try:
            limpia = validar_texto(frase, max_length=80)
        except ValueError:
            continue
        clave = limpia.casefold()
        if clave in vistas:
            continue
        vistas.add(clave)
        resultado.append(limpia)
        if len(resultado) >= MAX_FRASES_RAPIDAS:
            break
    return resultado


def guardar_frases_rapidas(ruta: Path, frases: list[str]) -> list[str]:
    """Valida y persiste la lista de frases rápidas en disco."""
    limpias = sanitizar_frases(frases)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(limpias, ensure_ascii=False, indent=2), encoding="utf-8")
    return limpias
