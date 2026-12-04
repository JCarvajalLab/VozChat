# Changelog — VozChat

Todos los cambios notables de este proyecto se documentarán en este archivo.
El formato se basa en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y este proyecto sigue [Semantic Versioning](https://semver.org/lang/es/).

## [Unreleased]

### Added
- **v0.2 — MVP + Panel de estado:**
  - Servidor local FastAPI en `127.0.0.1` con autenticación por token aleatorio de sesión (`X-VozChat-Token`), sin CORS abierto (`vozchat/servidor.py`).
  - Ventana propia con `pywebview` como punto de entrada por defecto en `vozchat/__main__.py` (manteniendo `--cli`, `--web`, `--texto` y `--probar`).
  - Control de velocidad (`formatear_velocidad_edge` en `vozchat/tts/edge.py`), volumen y reproducción simultánea opcional en audífonos ("escucharme") con `detener_reproduccion` inmediato (`vozchat/audio/reproductor.py`).
  - Panel de estado (`vozchat/diagnostico.py`): semáforo verde/amarillo/rojo para VB-Cable, salida configurada, motor Edge TTS, "escucharme", recordatorio de Discord y prueba de sonido con medidor de nivel.
  - Interfaz web oscura local (`vozchat/web/`) con Enter para hablar, selector de voz, velocidad, volumen, historial clicable y Panel de estado.
  - Pruebas de diagnóstico y API FastAPI (`tests/test_diagnostico.py`, `tests/test_servidor.py`) y verificación visual con subagente `browser`.

## [0.1.0] - 2026-12-04

### Added
- **v0.1 — Prueba de concepto (CLI):**
  - `requirements.txt` mínimo (`edge-tts`, `sounddevice`, `numpy`, `miniaudio`).
  - Configuración, validación de texto y limitador de tasa en `vozchat/config.py`.
  - Detección automática de `CABLE Input` (VB-Cable) y reproducción PCM en `vozchat/audio/`.
  - Motor TTS online con `edge-tts` y decodificación en memoria con `miniaudio` (`vozchat/tts/edge.py`).
  - CLI interactivo y flags (`--texto`, `--probar`, `--voz`, `--dispositivo`, `--listar-dispositivos`, `--listar-voces`) en `vozchat/__main__.py`.
  - 20 pruebas unitarias con mocks en `tests/` (`pytest`).

## [0.0.1] - 2026-12-04

### Added
- Inicialización del repositorio `JCarvajalLab/VozChat` bajo licencia MIT.
- Documentación de planificación (`docs/PLAN.md`), memoria viva (`docs/HISTORIAL.md`) y guía de agentes (`AGENTS.md`).
- Configuración base de seguridad y calidad: `.gitignore`, `.env.example`, `.gitleaks.toml`, `.pre-commit-config.yaml`, `SECURITY.md`.
- Flujos de GitHub Actions (`ci.yml`), `dependabot.yml` y plantillas de issues y pull requests.
- Skills propias en `.agents/skills/` y skills externas revisadas.
