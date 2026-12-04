# Historial y Contexto Vivo — VozChat

> **Propósito:** Resumen ejecutivo actualizado del proyecto. Permite que cualquier agente o chat nuevo entienda **qué hay hecho, cómo funciona y qué sigue** sin tener que leer todo el repositorio.
> **Regla:** Leer este archivo primero antes de trabajar en cualquier mejora, y actualizarlo al planificar o cerrar cada tarea/iteración.

---

## 1. Estado actual

- **Versión actual:** Iteración v0.5 (Instalación fácil — `VozChat.exe` portable) implementada — pendiente de revisión del PR hacia `develop` y liberación final a `main`.
- **Repositorio:** `JCarvajalLab/VozChat` (público, licencia MIT).
- **Ramas activas:**
  - `main` (protegida).
  - `develop` (protegida, contiene Iteración 0 a v0.4 + mejora visual).
  - `feature/v0.5-instalacion-facil` (lista para PR hacia `develop`).
- **Qué funciona hoy:**
  - **Ejecutable portable `dist/VozChat.exe`** (~46 MB, compilado con PyInstaller en modo ventana sin consola), verificado en vivo sirviendo la interfaz por HTTP 200.
  - **Rutas portables (`vozchat/rutas.py`):** `voces/`, `cache/` y `.venv-rvc/` viven junto a `VozChat.exe` para que todo sea autocontenido y fácil de respaldar o eliminar.
  - **Scripts:** `iniciar.bat`, `instalar_rvc.bat` (opcional para GPU NVIDIA/RVC) y `scripts/compilar_exe.ps1` + `VozChat.spec`.
  - **Guía de usuario:** `docs/INSTALACION.md` paso a paso (VB-Cable, Discord `CABLE Output`, voces y desinstalación).
  - **Suite completa:** 41/41 pruebas automatizadas (`pytest`) en verde y `pip-audit` sin vulnerabilidades.

---

## 2. Arquitectura y decisiones clave vigentes

- **Objetivo:** Escribir texto en una ventana local (`940x660` sin scroll externo) y que se reproduzca por **VB-Cable** (`CABLE Input` → `CABLE Output`).
- **Portabilidad y RVC opcional:** El `.exe` base pesa ~46 MB (Edge TTS + Piper). RVC no se incluye dentro del `.exe` (~4.5 GB); si el usuario quiere voces personalizadas, usa `instalar_rvc.bat` que instala `.venv-rvc/` dentro de la misma carpeta de VozChat (y el Panel de estado muestra esa ruta exacta).
- **Cola + Caché + Seguridad:** Caché SHA-256 en `cache/`, cola FIFO, FastAPI solo en `127.0.0.1` con token por sesión, `gitleaks` y `pip-audit` en CI.

---

## 3. Próximo a realizar

- **Revisión humana (Deo):**
  - Probar `dist\VozChat.exe` directamente con doble clic.
  - Revisar y mergear el PR de `feature/v0.5-instalacion-facil` → `develop` y luego abrir/aprobar el PR de release `develop` → `main` (`v0.5.0` / `v1.0.0`).
- **Hoja de ruta `v1.x` (mejoras futuras en `docs/PLAN.md`):**
  1. Mezclar micrófono real + voz TTS hacia VB-Cable (con botón para silenciar micrófono real).
  2. Bot de Discord, más idiomas, modo celular en red local, experimento modo directo (APO).

---

## 4. Registro cronológico de cambios

### [2026-12-04] Iteración v0.5 — Instalación fácil
- **Qué se hizo:**
  - Se creó `vozchat/rutas.py` y se adaptaron `servidor.py`, `piper.py`, `rvc.py`, `diagnostico.py` y `__main__.py` (`log_config=None` para PyInstaller sin consola).
  - Se crearon `VozChat.spec`, `scripts/compilar_exe.ps1`, `iniciar.bat`, `instalar_rvc.bat` y `docs/INSTALACION.md`.
  - Se compiló y verificó `dist/VozChat.exe` (~46 MB, HTTP 200).
- **Retrospectiva:** Pasar `log_config=None` a `uvicorn` fue clave para evitar bloqueos cuando PyInstaller corre con `console=False` (`sys.stdout` es `None`).

### [2026-12-04] Mejora visual de interfaz (pre-v0.5)
- **Qué se hizo:** Rediseño moderno/compacto (`940x660` fijo sin scroll), pestañas `Escribir` / `Estado`, y restauración del worker RVC persistente e importación de voces. Mergeado en `develop` (`ebbc888`).

### [2026-12-04] Iteraciones 0 a v0.4
- **Qué se hizo:** Cimientos Git/CI/seguridad, CLI `v0.1`, ventana `pywebview` + Panel de estado `v0.2`, comodidad `v0.3` (frases rápidas, cola, caché, atajo global, siempre visible, Piper) y voces personalizadas RVC `v0.4`.
