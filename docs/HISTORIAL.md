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
  - **Ejecutable portable `dist/VozChat.exe`** (~48 MB, compilado con PyInstaller en modo ventana sin consola), verificado en vivo.
  - **Rutas portables (`vozchat/rutas.py`):** `voces/` (creada automáticamente al iniciar), `cache/` y `.venv-rvc/` viven junto a `VozChat.exe`.
  - **Instalación y RVC opcional:** botones para descargar/instalar `.venv-rvc` con barra de progreso y desinstalar desde el Panel de estado, botón de descarga de VB-Cable, worker GPU persistente (`RMVPE` / `Harvest` / `PM`, `rms_mix_rate=0.25`), emparejamiento mejorado `.pth` ↔ `.index` y autodetección de parámetros (con toggle **Editar manual**).
  - **Escritura y diagnóstico:** barra de sugerencias ortográficas offline con el diccionario nativo de Windows (`vozchat/ortografia.py`, clic individual o **Corregir todo**), historial que recarga la frase en la caja, botones simplificados (**Abrir** y **↻**) y feedback visual en **Revisar de nuevo**.
  - **Scripts y guía:** `iniciar.bat`, `instalar_rvc.bat`, `scripts/compilar_exe.ps1`, `VozChat.spec` y `docs/INSTALACION.md`.
  - **Suite completa:** 53/53 pruebas automatizadas (`pytest`) en verde y `pip-audit` sin vulnerabilidades.

---

## 2. Arquitectura y decisiones clave vigentes

- **Objetivo:** Escribir texto en una ventana local (`960x720` fijo sin scroll externo) y que se reproduzca por **VB-Cable** (`CABLE Input` → `CABLE Output`).
- **Portabilidad y RVC opcional:** El `.exe` base pesa ~48 MB (Edge TTS + Piper). RVC no se incluye dentro del `.exe` (~4.5 GB); si el usuario quiere voces personalizadas, usa el instalador integrado / `instalar_rvc.bat` que instala `.venv-rvc/` dentro de la misma carpeta de VozChat.
- **Ortografía nativa:** `vozchat/ortografia.py` consulta `ISpellCheckerFactory` de Windows vía `ctypes` (0 dependencias externas) para mostrar sugerencias clicables en español.
- **Cola + Caché + Seguridad:** Caché SHA-256 en `cache/`, cola FIFO, FastAPI solo en `127.0.0.1` con token por sesión, `gitleaks` y `pip-audit` en CI.

---

## 3. Próximo a realizar

- **Revisión humana (Deo):**
  - Probar `dist\VozChat.exe` directamente con doble clic.
  - Revisar y mergear el PR de `feature/v0.5-instalacion-facil` → `develop` y luego abrir/aprobar el PR de release `develop` → `main` (`v0.5.0` / `v1.0.0`).
- **Hoja de ruta `v1.x` / futuras mejoras:**
  1. Mezclar micrófono real + voz TTS hacia VB-Cable (con botón para silenciar micrófono real).
  2. Evaluar motor Zero-Shot TTS local (`Fish Speech` / `XTTS-v2`) para clonar entonación/pausas con un clip de referencia de 5–15 s.
  3. Bot de Discord, más idiomas, modo celular en red local, experimento modo directo (APO).

---

## 4. Registro cronológico de cambios

### [2026-12-05] Cierre de v0.5 — Calidad RVC, ortografía nativa y UX
- **Qué se hizo:**
  - Se optimizó RVC con `RMVPE` / `Harvest` / `PM`, `rms_mix_rate=0.25`, emparejamiento `.pth` ↔ `.index` con sufijos de entrenamiento y autodetección de parámetros por voz (con check **Editar manual**).
  - Se añadió barra de sugerencias ortográficas offline con `ISpellChecker` de Windows (`vozchat/ortografia.py`), recarga del texto al pulsar Historial, feedback visual en **Revisar de nuevo**, creación automática de `voces/` al iniciar y simplificación a **Abrir** / **↻**.
  - Validación final: 53/53 `pytest`, `pip-audit` limpio y `dist/VozChat.exe` compilado (~48 MB).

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
