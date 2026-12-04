# Changelog — VozChat

Todos los cambios notables de este proyecto se documentarán en este archivo.
El formato se basa en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y este proyecto sigue [Semantic Versioning](https://semver.org/lang/es/).

## [Unreleased]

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
