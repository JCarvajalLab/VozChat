# VozChat

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/JCarvajalLab/VozChat/actions/workflows/ci.yml/badge.svg)](https://github.com/JCarvajalLab/VozChat/actions/workflows/ci.yml)

**Escribe texto en una ventana local y reprodúcelo por el micrófono virtual VB-Cable.**  
Ideal para comunicarte en Discord, juegos o videollamadas cuando no puedes hablar por micrófono. 100% gratuito, local y open source.

> **Versión actual:** `v0.5.0` — Ejecutable portable `VozChat.exe` + guía en [`docs/INSTALACION.md`](docs/INSTALACION.md). Consulta [`docs/HISTORIAL.md`](docs/HISTORIAL.md), [`CHANGELOG.md`](CHANGELOG.md) y [`docs/PLAN.md`](docs/PLAN.md).

---

## Arquitectura

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/arquitectura-dark.png">
  <img alt="Arquitectura local de VozChat" src="docs/img/arquitectura.png">
</picture>

*Diagrama generado con [stack-diagram](https://github.com/caru-ini/stack-diagram) (íconos: svgl / devicon / Lucide).*

## Cómo funciona

```mermaid
flowchart LR
    T["Texto escrito en VozChat"] --> TTS["Voz genérica: Edge TTS / Piper"]
    TTS --> V["VozChat (reproductor)"]
    V -->|"salida principal"| CI["CABLE Input (VB-Cable)"]
    V -.->|"opcional: escucharme"| AUD["Mis audífonos"]
    CI --> CO["CABLE Output"]
    CO --> D["Discord / juego / Meet: micrófono = CABLE Output"]
```

1. Escribes una frase en VozChat y presionas **Enter**.
2. VozChat genera el audio con **Edge TTS** (online) o **Piper** (offline, a partir de v0.3).
3. El audio se envía directamente a **CABLE Input** (VB-Cable).
4. En Discord o tu juego seleccionas **CABLE Output** como micrófono.

---

## Requisitos previstos

- **Sistema operativo:** Windows 10 / 11
- **Python:** 3.11+
- **Audio virtual:** [VB-Cable](https://vb-audio.com/Cable/) (requiere permisos de administrador y reinicio al instalar)

---

## Hoja de ruta

- **Iteración 0 (Cimientos):** Repo, licencia MIT, seguridad (`gitleaks`, `pip-audit`, Dependabot), CI y skills.
- **v0.1 — Prueba de concepto:** Texto → Edge TTS → `CABLE Input`.
- **v0.2 — MVP + Panel de estado:** Ventana propia (`pywebview`), selector de voz, velocidad, volumen, historial, "escucharme" y diagnóstico verde/amarillo/rojo de VB-Cable.
- **v0.3 — Comodidad:** Frases rápidas, cola de mensajes, caché, atajo global, siempre visible, Piper offline y tema oscuro.
- **v0.4 — Voces personalizadas:** Evaluación de RVC local (`voces/`).
- **v0.5 — Instalación fácil:** Empaquetado portable `VozChat.exe`, instalador opcional de RVC, corrector ortográfico nativo y guía en [`docs/INSTALACION.md`](docs/INSTALACION.md). ✅
- **v1.x — Mejoras:** Mezclar voz real + texto a la vez, motor Zero-Shot TTS local (`Fish Speech` / `XTTS-v2`), bot de Discord, más idiomas, modo celular en red local.

---

## Seguridad

- El servidor local solo escucha en `127.0.0.1` con token aleatorio por sesión.
- Revisa [`SECURITY.md`](SECURITY.md) para reportar vulnerabilidades.

---

## Licencia

Distribuido bajo la licencia **MIT**. Consulta [`LICENSE`](LICENSE) para más detalles.
