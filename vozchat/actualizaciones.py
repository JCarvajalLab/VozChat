"""Comprobación gratuita de nuevas versiones vía GitHub Releases y estado de Qwen3."""

from __future__ import annotations

import re
from pathlib import Path

import httpx

GITHUB_RELEASES_API = "https://api.github.com/repos/JCarvajalLab/VozChat/releases/latest"
GITHUB_RELEASES_WEB = "https://github.com/JCarvajalLab/VozChat/releases"

# Versiones mínimas probadas para .venv-qwen; subirlas aquí al publicar un Release
# que requiera actualizar los paquetes dentro del entorno aislado de Qwen3.
QWEN_VERSIONES_MINIMAS: dict[str, str] = {
    "faster-qwen3-tts": "0.1.0",
    "qwen-tts": "0.1.0",
}


def parsear_semver(version: str) -> tuple[int, ...]:
    """Extrae la tupla numérica de una etiqueta tipo 'v1.3.0' o '1.3.0'."""
    limpia = (version or "").strip().lstrip("vV")
    limpia = limpia.split("-", 1)[0].split("+", 1)[0]
    if not limpia:
        return ()
    partes = re.findall(r"\d+", limpia)
    return tuple(int(p) for p in partes)


def es_version_mayor(remota: str, local: str) -> bool:
    """Devuelve True solo si la versión remota es estrictamente mayor que la local."""
    v_rem = parsear_semver(remota)
    v_loc = parsear_semver(local)
    if not v_rem or not v_loc:
        return False
    largo = max(len(v_rem), len(v_loc))
    v_rem_pad = v_rem + (0,) * (largo - len(v_rem))
    v_loc_pad = v_loc + (0,) * (largo - len(v_loc))
    return v_rem_pad > v_loc_pad


def es_url_release_valida(url: str) -> bool:
    """Valida que la URL pertenezca únicamente al repositorio oficial de VozChat."""
    return bool(url) and url.startswith("https://github.com/JCarvajalLab/VozChat")


def consultar_actualizacion_github(
    version_actual: str,
    timeout: float = 3.0,
) -> dict[str, object]:
    """Consulta la API pública de GitHub Releases sin bloquear ni fallar si no hay red."""
    resultado: dict[str, object] = {
        "hay_actualizacion": False,
        "version_actual": version_actual,
        "version_remota": None,
        "url": GITHUB_RELEASES_WEB,
        "notas": "",
    }
    try:
        resp = httpx.get(
            GITHUB_RELEASES_API,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "VozChat-Updater",
            },
            timeout=timeout,
            follow_redirects=True,
        )
        if resp.status_code != 200:
            return resultado
        data = resp.json()
        tag = str(data.get("tag_name") or "").strip()
        html_url = str(data.get("html_url") or "").strip()
        if not es_url_release_valida(html_url):
            html_url = GITHUB_RELEASES_WEB
        if tag and es_version_mayor(tag, version_actual):
            resultado["hay_actualizacion"] = True
            resultado["version_remota"] = tag
            resultado["url"] = html_url
            resultado["notas"] = str(data.get("body") or "")[:300]
    except Exception:  # noqa: BLE001
        pass
    return resultado


def _leer_version_dist_info(site_packages: Path, prefijo_dist: str) -> str | None:
    """Lee la versión desde *.dist-info/METADATA sin abrir subprocesos Python."""
    if not site_packages.exists():
        return None
    for carpeta in site_packages.glob(f"{prefijo_dist}-*.dist-info"):
        meta = carpeta / "METADATA"
        if not meta.exists():
            continue
        try:
            for linea in meta.read_text(encoding="utf-8", errors="ignore").splitlines():
                if linea.lower().startswith("version:"):
                    return linea.split(":", 1)[1].strip()
        except OSError:
            continue
    return None


def estado_version_qwen(qwen_dir: Path) -> dict[str, object]:
    """Comprueba la versión instalada dentro de .venv-qwen frente a la mínima esperada."""
    site_packages = qwen_dir / "Lib" / "site-packages"
    if not qwen_dir.exists() or not site_packages.exists():
        return {
            "instalado": False,
            "paquete": None,
            "version_instalada": None,
            "version_minima": None,
            "requiere_actualizacion": False,
        }

    for paquete, dist_prefijo in (
        ("faster-qwen3-tts", "faster_qwen3_tts"),
        ("qwen-tts", "qwen_tts"),
    ):
        ver = _leer_version_dist_info(site_packages, dist_prefijo)
        if ver:
            minima = QWEN_VERSIONES_MINIMAS[paquete]
            return {
                "instalado": True,
                "paquete": paquete,
                "version_instalada": ver,
                "version_minima": minima,
                "requiere_actualizacion": es_version_mayor(minima, ver),
            }

    return {
        "instalado": False,
        "paquete": None,
        "version_instalada": None,
        "version_minima": None,
        "requiere_actualizacion": False,
    }
