# Historial y Contexto Vivo — VozChat

> **Propósito:** Resumen ejecutivo actualizado del proyecto. Permite que cualquier agente o chat nuevo entienda **qué hay hecho, cómo funciona y qué sigue** sin tener que leer todo el repositorio.
> **Regla:** Leer este archivo primero antes de trabajar en cualquier mejora, y actualizarlo al planificar o cerrar cada tarea/iteración.

---

## 1. Estado actual

- **Versión actual:** Iteración 0 (Cimientos) completada — pendiente de revisión y merge del PR hacia `develop` y luego `main`.
- **Repositorio:** `JCarvajalLab/VozChat` (público, licencia MIT).
- **Ramas activas:**
  - `main` (protegida, solo PR con CI en verde y merge commit).
  - `develop` (protegida, solo PR con CI en verde y merge commit).
  - `feature/iteracion-0-cimientos` (PR abierto hacia `develop`).
- **Qué funciona hoy:**
  - Estructura base, licencia MIT, `.gitignore`, `.env.example`, `.gitleaks.toml`, `.pre-commit-config.yaml`, `SECURITY.md`, `README.md`, `CHANGELOG.md`, `AGENTS.md` y `voces/README.md`.
  - 6 skills propias en `.agents/skills/` (`desarrollo`, `backend`, `ux-ui`, `seguridad`, `qa`, `docs`) + 3 skills externas auditadas e instaladas (`fastapi`, `python-testing-patterns`, `frontend-design`) registradas en `skills-lock.json`.
  - CI en `.github/workflows/ci.yml` (`gitleaks`, `pytest`, `pip-audit`), `dependabot.yml`, plantillas de issues y PR.

---

## 2. Arquitectura y decisiones clave vigentes

- **Objetivo:** Escribir texto en una ventana local y que se reproduzca por el micrófono virtual **VB-Cable** (`CABLE Input` → `CABLE Output` en Discord/juegos).
- **Sin micrófono real ni bandeja en v0.x:** No se mezcla el micrófono principal ni se usa menú en la bandeja del sistema (eso quedó como mejora #1 de `v1.x`).
- **Panel de estado:** Diagnóstico verde/amarillo/rojo para verificar VB-Cable, salida de audio, motor de voz y prueba rápida.
- **Stack definido:** Python 3.11, FastAPI (`127.0.0.1` + token por sesión), HTML/CSS/JS en ventana propia (`pywebview`), `edge-tts` (online), `Piper` (offline en v0.3), `sounddevice` + `numpy`.
- **Flujo Git:** Ramas `feature/*` → PR con merge commit → `develop` → PR con merge commit → `main` (sin squash ni rebase; Deo aprueba y mergea).
- **Seguridad:** `.gitignore` estricto, `gitleaks` en pre-commit y CI, `pip-audit` en CI, `Dependabot` semanal, `SECURITY.md`, y auditoría de skills externas antes de instalarlas.

---

## 3. Próximo a realizar

- **Revisión humana (Deo):** Revisar y aprobar el PR de `feature/iteracion-0-cimientos` → `develop` (y luego `develop` → `main` si corresponde).
- **Iteración v0.1 (Prueba de concepto):**
  - Crear `requirements.txt` mínimo (`edge-tts`, `sounddevice`, `numpy`, `pytest`, etc.).
  - Implementar script/módulo base: texto → `edge-tts` → reproducción en `CABLE Input` (`vozchat/audio/`, `vozchat/tts/edge.py`).
  - Pruebas unitarias con mocks en `tests/`.
  - Validar con Deo en Discord que un amigo escuche la frase.

---

## 4. Registro cronológico de cambios

### [2026-12-04] Iteración 0 — Cimientos
- **Qué se hizo:**
  - Se inicializó Git y se creó el repositorio público `JCarvajalLab/VozChat` bajo licencia MIT.
  - Se configuraron `main` y `develop` con protección de ramas (PR obligatorio + status checks de CI) y política de **solo merge commit** (squash y rebase deshabilitados).
  - Se crearon `.gitignore`, `.env.example`, `.gitleaks.toml`, `.pre-commit-config.yaml`, `SECURITY.md`, `README.md`, `CHANGELOG.md`, `AGENTS.md` y `voces/README.md`.
  - Se crearon las 6 skills propias (`desarrollo`, `backend`, `ux-ui`, `seguridad`, `qa`, `docs`) con la regla obligatoria de lectura/actualización de `docs/HISTORIAL.md`.
  - Se revisaron (sin scripts ejecutables, solo Markdown/licencia) y se instalaron las 3 skills externas (`fastapi`, `python-testing-patterns`, `frontend-design`).
  - Se configuró `.github/workflows/ci.yml` (`gitleaks`, `pytest`, `pip-audit`), `dependabot.yml` y plantillas de issues/PR.
- **Retrospectiva:** Todo el andamiaje de seguridad, Git y memoria viva quedó automatizado desde el inicio; en v0.1 se añadirá `requirements.txt` y los primeros tests en `tests/`.

### [2026-12-04] Planificación inicial aprobada
- **Qué se hizo:** Se definió el alcance de VozChat (`docs/PLAN.md` v4), se descartó VoiceMeeter/bandeja para v0.x, se incorporó el Panel de estado, se priorizó "mezclar voz real + texto" para `v1.x`, y se creó `docs/HISTORIAL.md` como memoria viva del proyecto.
- **Archivos creados:** `docs/PLAN.md`, `docs/HISTORIAL.md`, `PROMPT_INICIO.md`.
