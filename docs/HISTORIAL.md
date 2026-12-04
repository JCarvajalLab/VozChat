# Historial y Contexto Vivo — VozChat

> **Propósito:** Resumen ejecutivo actualizado del proyecto. Permite que cualquier agente o chat nuevo entienda **qué hay hecho, cómo funciona y qué sigue** sin tener que leer todo el repositorio.
> **Regla:** Leer este archivo primero antes de trabajar en cualquier mejora, y actualizarlo al planificar o cerrar cada tarea/iteración.

---

## 1. Estado actual

- **Versión actual:** Pre-Iteración 0 (solo planificación aprobada)
- **Rama activa:** Pendiente de inicializar Git (`main` y `develop`)
- **Qué funciona hoy:** Nada implementado aún; la carpeta contiene `docs/PLAN.md`, `docs/HISTORIAL.md` y `PROMPT_INICIO.md`.

---

## 2. Arquitectura y decisiones clave vigentes

- **Objetivo:** Escribir texto en una ventana local y que se reproduzca por el micrófono virtual **VB-Cable** (`CABLE Input` → `CABLE Output` en Discord/juegos).
- **Sin micrófono real ni bandeja en v0.x:** No se mezcla el micrófono principal ni se usa menú en la bandeja del sistema (eso quedó como mejora #1 de `v1.x`).
- **Panel de estado:** Diagnóstico verde/amarillo/rojo para verificar VB-Cable, salida de audio, motor de voz y prueba rápida.
- **Stack definido:** Python 3.11, FastAPI (`127.0.0.1`), HTML/CSS/JS en ventana propia (`pywebview`), `edge-tts` (online), `Piper` (offline en v0.3), `sounddevice` + `numpy`.
- **Flujo Git:** Ramas `feature/*` → PR con merge commit → `develop` → PR con merge commit → `main` (sin squash ni rebase; Deo aprueba y mergea).

---

## 3. Próximo a realizar

- **Iteración 0 (Cimientos):**
  - Crear repo público `JCarvajalLab/VozChat` (MIT) con `gh`.
  - Configurar `.gitignore`, `.env.example`, `gitleaks`, `.pre-commit-config.yaml`, `SECURITY.md`, `AGENTS.md` y CI en `.github/`.
  - Crear las 6 skills propias (`.agents/skills/`) e instalar las 3 externas tras revisarlas.
  - Configurar ramas `main` y `develop` con protección y solo merge commit.

---

## 4. Registro cronológico de cambios

### [2026-12-04] Planificación inicial aprobada
- **Qué se hizo:** Se definió el alcance de VozChat (`docs/PLAN.md` v4), se descartó VoiceMeeter/bandeja para v0.x, se incorporó el Panel de estado, se priorizó "mezclar voz real + texto" para `v1.x`, y se creó `docs/HISTORIAL.md` como memoria viva del proyecto.
- **Archivos creados:** `docs/PLAN.md`, `docs/HISTORIAL.md`, `PROMPT_INICIO.md`.
