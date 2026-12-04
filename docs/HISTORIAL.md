# Historial y Contexto Vivo — VozChat

> **Propósito:** Resumen ejecutivo actualizado del proyecto. Permite que cualquier agente o chat nuevo entienda **qué hay hecho, cómo funciona y qué sigue** sin tener que leer todo el repositorio.
> **Regla:** Leer este archivo primero antes de trabajar en cualquier mejora, y actualizarlo al planificar o cerrar cada tarea/iteración.

---

## 1. Estado actual

- **Versión actual:** Iteración v0.3 (Comodidad) implementada — pendiente de revisión del PR hacia `develop`.
- **Repositorio:** `JCarvajalLab/VozChat` (público, licencia MIT).
- **Ramas activas:**
  - `main` (protegida; PR #3 abierto para publicar hacia `main`).
  - `develop` (protegida, contiene Iteración 0 + v0.1 + v0.2).
  - `feature/v0.3-comodidad` (lista para PR hacia `develop`).
- **Qué funciona hoy:**
  - Ventana propia (`pywebview`) conectada a FastAPI local (`127.0.0.1`) protegida con token aleatorio por sesión (`X-VozChat-Token`).
  - **v0.3 Comodidad:** frases rápidas editables (`jaja`, `espera`, `gg`, `no puedo hablar`), cola secuencial de mensajes, caché de audio en memoria/disco (`cache/`), modo **Siempre visible**, atajo global `Ctrl+Shift+Espacio` en Windows (`RegisterHotKey`) y respaldo TTS offline con **Piper** (`piper-tts`) si hay modelos `.onnx` en `voces/`.
  - **v0.2 MVP + Panel de estado:** Enter para hablar, Detener, selector de voz, velocidad, volumen, Escucharme (audífonos filtrados a dispositivos principales de Windows, estéreo con remuestreo nativo), historial sin duplicados y Panel de estado verde/amarillo/rojo.
  - 35 pruebas automatizadas (`pytest`) en verde.

---

## 2. Arquitectura y decisiones clave vigentes

- **Objetivo:** Escribir texto en una ventana local y que se reproduzca por el micrófono virtual **VB-Cable** (`CABLE Input` → `CABLE Output` en Discord/juegos).
- **Cola + Caché:** Los mensajes se sintetizan con caché SHA-256 (`vozchat/cache.py`) y se encolan en `ColaMensajes` (`vozchat/cola.py`) para sonar en orden sin pisarse.
- **Respaldo offline Piper:** Si `edge-tts` falla y existe un `.onnx` en `voces/` o `modelos_piper/`, `vozchat/tts/piper.py` sintetiza offline automáticamente y el Panel de estado lo muestra en amarillo.
- **Atajo global sin hooks invasivos:** `vozchat/atajos.py` usa `RegisterHotKey` de Win32 (`Ctrl+Shift+Espacio`) en lugar de hooks globales de teclado.
- **Audio Windows:** `Windows DirectSound` para listar solo dispositivos reales de salida y remuestreo en `reproductor.py` para compatibilidad con auriculares inalámbricos.

---

## 3. Próximo a realizar

- **Revisión humana (Deo):**
  - Revisar y mergear el PR de `feature/v0.3-comodidad` → `develop` (y el PR #3 hacia `main` si corresponde).
- **Iteración v0.4 (Voces personalizadas):**
  - Evaluar RVC local usando la carpeta `voces/` (vacía en el repo) y documentar política de uso responsable.
- **Iteración v0.5 (Instalación fácil):**
  - Empaquetado `.exe` portable con PyInstaller y guía con capturas (`docs/INSTALACION.md`).

---

## 4. Registro cronológico de cambios

### [2026-12-04] Iteración v0.3 — Comodidad
- **Qué se hizo:**
  - Se añadió `vozchat/cache.py` (caché SHA-256 en memoria y `cache/`), `vozchat/frases.py` (frases rápidas editables) y `vozchat/cola.py` (cola FIFO de reproducción).
  - Se añadió `vozchat/tts/piper.py` (`piper-tts` offline) y se actualizó `vozchat/diagnostico.py` para estado amarillo en modo offline.
  - Se añadió `vozchat/atajos.py` (`Ctrl+Shift+Espacio` en Windows) y modo **Siempre visible** (`on_top`) en `vozchat/__main__.py` y `vozchat/servidor.py`.
  - Se actualizó la UI (`vozchat/web/`) y se agregaron `tests/test_comodidad.py` y `tests/test_piper.py` (35 tests en total).

### [2026-12-04] Iteración v0.2 — MVP + Panel de estado
- **Qué se hizo:** FastAPI `127.0.0.1` + token, ventana `pywebview`, velocidad, volumen, Escucharme (estéreo + remuestreo + dispositivos principales de Windows), historial sin duplicados y Panel de estado. Mergeado en `develop` (`ee4d98d`).

### [2026-12-04] Iteración v0.1 — Prueba de concepto (CLI)
- **Qué se hizo:** CLI `python -m vozchat` (`edge-tts` → `miniaudio` → `sounddevice` → `CABLE Input`) y 20 tests.

### [2026-12-04] Iteración 0 — Cimientos
- **Qué se hizo:** Repo `JCarvajalLab/VozChat` (MIT), ramas protegidas, `.gitignore`, `gitleaks`, `pip-audit`, Dependabot, `AGENTS.md`, 6 skills propias + 3 externas.
