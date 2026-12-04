# Historial y Contexto Vivo — VozChat

> **Propósito:** Resumen ejecutivo actualizado del proyecto. Permite que cualquier agente o chat nuevo entienda **qué hay hecho, cómo funciona y qué sigue** sin tener que leer todo el repositorio.
> **Regla:** Leer este archivo primero antes de trabajar en cualquier mejora, y actualizarlo al planificar o cerrar cada tarea/iteración.

---

## 1. Estado actual

- **Versión actual:** Iteración v0.2 (MVP + Panel de estado) implementada — pendiente de revisión del PR hacia `develop` y prueba en partida real.
- **Repositorio:** `JCarvajalLab/VozChat` (público, licencia MIT).
- **Ramas activas:**
  - `main` (protegida; PR #3 abierto para publicar `v0.1.0`).
  - `develop` (protegida, contiene Iteración 0 + v0.1).
  - `feature/v0.2-mvp-panel-estado` (lista para PR hacia `develop`).
- **Qué funciona hoy:**
  - Ventana propia (`pywebview`) conectada a FastAPI local (`127.0.0.1`, puerto libre o `--puerto`) protegida con token aleatorio por sesión (`X-VozChat-Token`).
  - Caja de texto con **Enter para hablar**, botón **Detener**, selector de voz en español (`edge-tts`), control de velocidad (`0.5x–2.0x`), volumen (`0%–200%`), **Escucharme (audífonos)** simultáneo e historial clicable.
  - **Panel de estado** verde/amarillo/rojo (`vozchat/diagnostico.py`): detecta `CABLE Input`, salida activa, Edge TTS, monitoreo, recordatorio de Discord y botón **Probar sonido** con medidor de nivel.
  - 26 pruebas automatizadas (`pytest`) en verde y verificación visual con subagente `browser` sin errores.

---

## 2. Arquitectura y decisiones clave vigentes

- **Objetivo:** Escribir texto en una ventana local y que se reproduzca por el micrófono virtual **VB-Cable** (`CABLE Input` → `CABLE Output` en Discord/juegos).
- **Seguridad del servidor local:** FastAPI enlaza únicamente a `127.0.0.1`, deshabilita Swagger/OpenAPI en producción, no abre CORS y exige `X-VozChat-Token` (inyectado en `<meta name="vozchat-token">` al servir `/`) validado con `secrets.compare_digest`. La UI usa `textContent` para evitar XSS.
- **Reproducción dual ("escucharme"):** Cuando se activan audífonos opcionales además de `CABLE Input`, se usan hilos paralelos con `sounddevice.OutputStream` y `threading.Event` para poder detener ambos de inmediato.
- **Decodificación MP3 sin `ffmpeg`:** `miniaudio` decodifica Edge TTS a `float32` en memoria.
- **Sin micrófono real ni bandeja en v0.x:** Mezclar voz real + texto queda como mejora #1 de `v1.x`.

---

## 3. Próximo a realizar

- **Prueba manual de v0.2 (Deo):**
  - Ejecutar `.\.venv\Scripts\python.exe -m vozchat` para abrir la ventana propia, revisar el Panel de estado, probar "Escucharme" y usarlo en una partida real.
  - Revisar y mergear el PR de `feature/v0.2-mvp-panel-estado` → `develop` (y el PR #3 `develop` → `main`).
- **Iteración v0.3 (Comodidad):**
  - Frases rápidas editables ("jaja", "espera", "gg", "no puedo hablar").
  - Cola de mensajes si escribes varios seguidos y caché de frases frecuentes.
  - Atajo global (`Ctrl+Shift+Espacio`) para enfocar la ventana y modo "siempre visible" encima del juego.
  - Motor offline de respaldo con **Piper** cuando no haya internet.

---

## 4. Registro cronológico de cambios

### [2026-12-04] Iteración v0.2 — MVP + Panel de estado
- **Qué se hizo:**
  - Se añadió `vozchat/diagnostico.py` (semáforo verde/amarillo/rojo y acciones rápidas).
  - Se amplió `vozchat/tts/edge.py` con control de velocidad (`formatear_velocidad_edge`) y `verificar_edge_tts_async`.
  - Se amplió `vozchat/audio/reproductor.py` con volumen, medidor RMS y reproducción dual simultánea hacia `CABLE Input` + audífonos (`OutputStream` + `_EVENTO_DETENER`).
  - Se creó `vozchat/servidor.py` (FastAPI en `127.0.0.1` + token por sesión) y la interfaz oscura en `vozchat/web/` (`index.html`, `styles.css`, `app.js`).
  - Se actualizó `vozchat/__main__.py` para lanzar ventana `pywebview` por defecto (conservando `--cli`, `--web`, `--texto`, `--probar`).
  - Se añadieron `tests/test_diagnostico.py` y `tests/test_servidor.py` (26 tests en total) y se verificó visualmente con `browser`.
- **Retrospectiva:** Se fijó `opentelemetry-api>=1.44.0,<1.46.0` junto a `fastapi>=0.165.0` para evitar un `TypeError` de telemetría en `TestClient` manteniendo `starlette>=1.10.0` libre de vulnerabilidades en `pip-audit`.

### [2026-12-04] Iteración v0.1 — Prueba de concepto (CLI)
- **Qué se hizo:** CLI `python -m vozchat` (`edge-tts` → `miniaudio` → `sounddevice` → `CABLE Input`), validación de texto/tasa y 20 tests unitarios. Validado en vivo por Deo con VB-Cable.

### [2026-12-04] Iteración 0 — Cimientos
- **Qué se hizo:** Repo `JCarvajalLab/VozChat` (MIT), ramas protegidas (`main`/`develop`), solo merge commit, `.gitignore`, `gitleaks`, `pip-audit`, Dependabot, `AGENTS.md`, 6 skills propias + 3 externas.
