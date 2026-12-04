# Historial y Contexto Vivo — VozChat

> **Propósito:** Resumen ejecutivo actualizado del proyecto. Permite que cualquier agente o chat nuevo entienda **qué hay hecho, cómo funciona y qué sigue** sin tener que leer todo el repositorio.
> **Regla:** Leer este archivo primero antes de trabajar en cualquier mejora, y actualizarlo al planificar o cerrar cada tarea/iteración.

---

## 1. Estado actual

- **Versión actual:** Iteración v0.4 (Voces personalizadas RVC) implementada — pendiente de revisión del PR hacia `develop`.
- **Repositorio:** `JCarvajalLab/VozChat` (público, licencia MIT).
- **Ramas activas:**
  - `main` (protegida).
  - `develop` (protegida, contiene Iteración 0 + v0.1 + v0.2 + v0.3).
  - `feature/v0.4-voces-rvc` (lista para PR hacia `develop`).
- **Qué funciona hoy:**
  - Ventana propia (`pywebview`) conectada a FastAPI local (`127.0.0.1`) con token aleatorio por sesión.
  - **v0.4 RVC opcional:** `vozchat/tts/rvc.py` detecta modelos `.pth`/`.index` en `voces/` (vacía en el repo) y aplica conversión de timbre sobre Edge TTS/Piper con ajuste de tono (`-12` a `+12` st) y caché local si `rvc-python` está instalado. Evaluación documentada en `docs/EVALUACION_RVC.md`.
  - **v0.3 Comodidad:** frases rápidas editables, cola FIFO, caché SHA-256, Siempre visible (`on_top`), atajo global `Ctrl+Shift+Espacio` y respaldo offline con Piper.
  - **v0.2 MVP + Panel de estado:** Enter para hablar, Detener, selector de voz, velocidad, volumen, Escucharme, historial sin duplicados y diagnóstico verde/amarillo/rojo.
  - 40 pruebas automatizadas (`pytest`) en verde.

---

## 2. Arquitectura y decisiones clave vigentes

- **RVC opcional y desacoplado:** No se incluye PyTorch (~2.5 GB) en `requirements.txt` ni modelos en `voces/` (`.pth`/`.index` bloqueados en `.gitignore`). Quien quiera voces personalizadas instala `rvc-python` (idealmente con GPU CUDA) y coloca sus `.pth` en `voces/`.
- **Cola + Caché:** Los mensajes pasan por caché SHA-256 (incluyendo modelo/tono RVC si está activo) y se encolan en `ColaMensajes`.
- **Seguridad:** FastAPI solo en `127.0.0.1`, token por sesión, `textContent` en UI, `gitleaks` y `pip-audit` en CI.

---

## 3. Próximo a realizar

- **Revisión humana (Deo):** Revisar y mergear el PR de `feature/v0.4-voces-rvc` → `develop`.
- **Iteración v0.5 (Instalación fácil):**
  - Empaquetado `.exe` portable con **PyInstaller** (`iniciar.bat` / spec).
  - Guía de instalación paso a paso con capturas en `docs/INSTALACION.md` (`docs/img/`).

---

## 4. Registro cronológico de cambios

### [2026-12-04] Mejora visual de interfaz (pre-v0.5)
- **Qué se hizo:**
  - Rediseño completo de `vozchat/web/` (`index.html`, `styles.css`, `app.js`) con paleta cálida, íconos SVG, pestañas `Escribir` / `Estado` y ventana compacta (`900x610` en `vozchat/__main__.py`) para que quepa sin scroll junto al juego.
  - Verificado visualmente con `browser` a `900x610` (0 errores de consola/red) y `40/40` tests pasando (`pytest`).

### [2026-12-04] Iteración v0.4 — Voces personalizadas (RVC)
- **Qué se hizo:**
  - Se documentó la evaluación técnica y política de uso responsable en `docs/EVALUACION_RVC.md` y se actualizó `voces/README.md`.
  - Se creó `vozchat/tts/rvc.py` (escaneo seguro de `.pth`/`.index`, detección de GPU CUDA / `rvc_python`, conversión de timbre y pitch).
  - Se integró la fila RVC en `vozchat/diagnostico.py`, el flujo + caché en `vozchat/servidor.py` y el selector + slider de tono en `vozchat/web/`.
  - Se añadieron pruebas en `tests/test_rvc.py` (40 tests en total).

### [2026-12-04] Iteración v0.3 — Comodidad
- **Qué se hizo:** Frases rápidas editables, cola FIFO, caché SHA-256, Piper offline, Siempre visible y atajo global `Ctrl+Shift+Espacio`. Mergeado en `develop` (`9900c3c`).

### [2026-12-04] Iteración v0.2 — MVP + Panel de estado
- **Qué se hizo:** FastAPI `127.0.0.1` + token, ventana `pywebview`, velocidad, volumen, Escucharme, historial sin duplicados y Panel de estado. Mergeado en `develop` (`ee4d98d`).

### [2026-12-04] Iteración v0.1 — Prueba de concepto (CLI) y Iteración 0 — Cimientos
- **Qué se hizo:** Repo `JCarvajalLab/VozChat` (MIT), seguridad (`gitleaks`, `pip-audit`, Dependabot) y CLI `edge-tts` → `CABLE Input`.
