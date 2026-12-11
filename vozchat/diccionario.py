"""Diccionario de pronunciación personal editable para VozChat."""

from __future__ import annotations

import json
import re
from pathlib import Path

from vozchat.config import validar_texto

REGLAS_POR_DEFECTO: dict[str, str] = {
    "gg": "yiyi",
    "wtf": "what the fuck",
    "afk": "a efe ka",
    "brb": "ya vuelvo",
}
MAX_REGLAS_DICCIONARIO = 60


def sanitizar_reglas(reglas: dict[str, str]) -> dict[str, str]:
    """Limpia, valida y acota el diccionario clave -> pronunciación."""
    if not isinstance(reglas, dict):
        return {}
    resultado: dict[str, str] = {}
    for clave_raw, valor_raw in reglas.items():
        if not isinstance(clave_raw, str) or not isinstance(valor_raw, str):
            continue
        clave = re.sub(r"\s+", " ", clave_raw).strip().casefold()
        if not clave or len(clave) > 40:
            continue
        try:
            valor = validar_texto(valor_raw, max_length=80)
        except ValueError:
            continue
        resultado[clave] = valor
        if len(resultado) >= MAX_REGLAS_DICCIONARIO:
            break
    return resultado


def cargar_diccionario(ruta: Path) -> dict[str, str]:
    """Carga el diccionario desde JSON o devuelve las reglas predeterminadas."""
    if not ruta.exists():
        return dict(REGLAS_POR_DEFECTO)
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        if not isinstance(datos, dict):
            return dict(REGLAS_POR_DEFECTO)
        return sanitizar_reglas(datos)
    except Exception:  # noqa: BLE001
        return dict(REGLAS_POR_DEFECTO)


def guardar_diccionario(ruta: Path, reglas: dict[str, str]) -> dict[str, str]:
    """Valida y persiste el diccionario en disco."""
    limpias = sanitizar_reglas(reglas)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(limpias, ensure_ascii=False, indent=2), encoding="utf-8")
    return limpias


def aplicar_diccionario(texto: str, reglas: dict[str, str]) -> str:
    """Reemplaza palabras/expresiones en una sola pasada sin recursión."""
    if not texto or not reglas:
        return texto
    limpias = sanitizar_reglas(reglas)
    if not limpias:
        return texto

    claves_ordenadas = sorted(limpias.keys(), key=len, reverse=True)
    patron = re.compile(
        r"(?<!\w)(?:" + "|".join(re.escape(c) for c in claves_ordenadas) + r")(?!\w)",
        re.IGNORECASE,
    )
    return patron.sub(lambda m: limpias.get(m.group(0).casefold(), m.group(0)), texto)
