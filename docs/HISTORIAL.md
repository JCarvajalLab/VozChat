# Historial y Contexto Vivo — VozChat

> **Propósito:** Resumen ejecutivo actualizado del proyecto. Permite que cualquier agente o chat nuevo entienda **qué hay hecho, cómo funciona y qué sigue** sin tener que leer todo el repositorio.
> **Regla:** Leer este archivo primero antes de trabajar en cualquier mejora, y actualizarlo al planificar o cerrar cada tarea/iteración.

---

## 1. Estado actual

- **Versión actual:** Iteración v0.1 (Prueba de concepto) implementada — pendiente de revisión del PR hacia `develop` y prueba real en Discord con VB-Cable.
- **Repositorio:** `JCarvajalLab/VozChat` (público, licencia MIT).
- **Ramas activas:**
  - `main` (protegida, solo PR con CI en verde y merge commit).
  - `develop` (protegida, solo PR con CI en verde y merge commit; contiene Iteración 0).
  - `feature/v0.1-prueba-concepto` (lista para PR hacia `develop`).
- **Qué funciona hoy:**
  - Cimientos completos: `LICENSE`, `.gitignore`, `.env.example`, `.gitleaks.toml`, `.pre-commit-config.yaml`, `SECURITY.md`, `AGENTS.md`, 6 skills propias + 3 externas, CI (`gitleaks`, `pytest`, `pip-audit`) y Dependabot.
  - Prueba de concepto CLI (`python -m vozchat`): detecta `CABLE Input`, valida texto y tasa por segundo, sintetiza voz con `edge-tts`, decodifica MP3 en memoria con `miniaudio` (sin `ffmpeg` externo) y reproduce por `sounddevice`.
  - 20 pruebas unitarias con mocks en `tests/` (corren sin hardware de audio ni internet).

---

## 2. Arquitectura y decisiones clave vigentes

- **Objetivo:** Escribir texto en una ventana local y que se reproduzca por el micrófono virtual **VB-Cable** (`CABLE Input` → `CABLE Output` en Discord/juegos).
- **Decodificación MP3 sin `ffmpeg`:** Se eligió `miniaudio` para decodificar los bytes MP3 de `edge-tts` a PCM `float32` en memoria, evitando depender de binarios externos y manteniendo el camino hacia una app portable en `v0.5`.
- **Sin micrófono real ni bandeja en v0.x:** No se mezcla el micrófono principal ni se usa menú en la bandeja del sistema (eso quedó como mejora #1 de `v1.x`).
- **Panel de estado:** Diagnóstico verde/amarillo/rojo (se implementa en `v0.2`) para verificar VB-Cable, salida de audio, motor de voz y prueba rápida.
- **Stack definido:** Python 3.11, FastAPI (`127.0.0.1` + token por sesión), HTML/CSS/JS en ventana propia (`pywebview`), `edge-tts` (online), `Piper` (offline en v0.3), `sounddevice` + `numpy` + `miniaudio`.
- **Flujo Git:** Ramas `feature/*` → PR con merge commit → `develop` → PR con merge commit → `main` (sin squash ni rebase; Deo aprueba y mergea).

---

## 3. Próximo a realizar

- **Prueba manual de v0.1 (Deo):**
  - Instalar [VB-Cable](https://vb-audio.com/Cable/) si aún no está instalado (requiere reiniciar Windows).
  - Ejecutar `.\.venv\Scripts\python.exe -m vozchat --probar` o en modo interactivo y validar en Discord con `CABLE Output` como micrófono.
  - Revisar y mergear el PR de `feature/v0.1-prueba-concepto` → `develop` (y luego `develop` → `main` con tag `v0.1.0` si queda validado).
- **Iteración v0.2 (MVP + Panel de estado):**
  - Servidor FastAPI en `127.0.0.1` con token aleatorio por sesión.
  - Ventana propia con `pywebview` + UI HTML/CSS/JS (caja de texto, selector de voz, velocidad, volumen, historial, Detener, "escucharme").
  - `vozchat/diagnostico.py`: Panel de estado verde/amarillo/rojo con detección de VB-Cable y prueba rápida.

---

## 4. Registro cronológico de cambios

### [2026-12-04] Iteración v0.1 — Prueba de concepto (CLI)
- **Qué se hizo:**
  - Se creó `requirements.txt` (`edge-tts`, `sounddevice`, `numpy`, `miniaudio`).
  - Se implementó `vozchat/config.py` (configuración por entorno, `validar_texto`, `LimitadorTasa`).
  - Se implementó `vozchat/audio/dispositivos.py` y `reproductor.py` (detección automática de `CABLE Input` y reproducción PCM con `sounddevice`).
  - Se implementó `vozchat/tts/edge.py` (síntesis `edge-tts` + decodificación MP3 en memoria con `miniaudio`) y `vozchat/__main__.py` (CLI interactivo y flags).
  - Se agregaron 20 pruebas unitarias en `tests/` (`test_config.py`, `test_dispositivos.py`, `test_reproductor.py`, `test_edge_tts.py`, `test_cli.py`).
- **Retrospectiva:** Usar `miniaudio` evita pedir `ffmpeg` en Windows y facilita la portabilidad futura; las pruebas con mocks permiten validar toda la lógica en CI sin tarjeta de sonido.

### [2026-12-04] Iteración 0 — Cimientos
- **Qué se hizo:**
  - Se inicializó Git y se creó el repositorio público `JCarvajalLab/VozChat` bajo licencia MIT.
  - Se configuraron `main` y `develop` con protección de ramas (PR obligatorio + status checks de CI) y política de **solo merge commit**.
  - Se crearon `.gitignore`, `.env.example`, `.gitleaks.toml`, `.pre-commit-config.yaml`, `SECURITY.md`, `README.md`, `CHANGELOG.md`, `AGENTS.md` y `voces/README.md`.
  - Se crearon las 6 skills propias + 3 externas auditadas y se configuró `.github/workflows/ci.yml` (`gitleaks`, `pytest`, `pip-audit`), `dependabot.yml` y plantillas.

### [2026-12-04] Planificación inicial aprobada
- **Qué se hizo:** Se definió el alcance de VozChat (`docs/PLAN.md` v4), se descartó VoiceMeeter/bandeja para v0.x, se incorporó el Panel de estado, se priorizó "mezclar voz real + texto" para `v1.x`, y se creó `docs/HISTORIAL.md` como memoria viva del proyecto.
