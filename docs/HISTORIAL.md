# Historial y Contexto Vivo — VozChat

> **Propósito:** Resumen ejecutivo actualizado del proyecto. Permite que cualquier agente o chat nuevo entienda **qué hay hecho, cómo funciona y qué sigue** sin tener que leer todo el repositorio.
> **Regla:** Leer este archivo primero antes de trabajar en cualquier mejora, y actualizarlo al planificar o cerrar cada tarea/iteración.

---

## 1. Estado actual

- **Versión actual:** `v1.0.0` (mezclador en vivo de micrófono real + TTS/RVC) lista en `feature/v1.0-mezclador-micro` para PR hacia `develop` y liberación a `main`.
- **Repositorio:** `JCarvajalLab/VozChat` (público, licencia MIT, releases publicados hasta `v0.5.2`).
- **Ramas activas:**
  - `main` (producción, contiene hasta `v0.5.2`).
  - `develop` (integración, contiene hasta `v0.5.2`).
  - `feature/v1.0-mezclador-micro` (mezclador Micrófono + TTS, altímetro en vivo y pruebas).
- **Qué funciona hoy:**
  - **Puente mezclador Micrófono + TTS (`vozchat/audio/mezclador.py`):** captura micrófono físico (`listar_dispositivos_entrada`) y lo mezcla en vivo con TTS/RVC hacia `CABLE Input` (`_BLOQUE_FRAMES = 1024`, `_LATENCIA_STREAM = 0.06`, cola acotada a ~120 ms), con botón **Silenciar micro**, medidor en vivo (`GET /api/microfono/nivel`) y monitoreo sin eco.
  - **Ejecutable portable `dist/VozChat.exe`** (~48 MB, compilado con PyInstaller en modo ventana sin consola `960x750`).
  - **Rutas portables (`vozchat/rutas.py`):** `voces/` (creada automáticamente al iniciar), `cache/` y `.venv-rvc/` (~5.85 GB) viven junto a `VozChat.exe`.
  - **Instalación y RVC opcional:** botones para descargar/instalar `.venv-rvc` con barra de progreso y desinstalar desde el Panel de estado, detección en vivo de VB-Cable/audífonos en *Revisar de nuevo*, worker GPU persistente (`RMVPE` / `Harvest` / `PM`, `rms_mix_rate=0.25`), emparejamiento mejorado `.pth` ↔ `.index` y autodetección de parámetros (con toggle **Editar manual**).
  - **Escritura, accesibilidad y diagnóstico:** barra de sugerencias ortográficas offline (`vozchat/ortografia.py`), historial que recarga la frase en la caja, botones **Abrir** y **↻**, README bilingüe (`README.md` + `README.es.md`) destacando accesibilidad/apoyo al habla.
  - **Suite completa:** 56/56 pruebas automatizadas (`pytest`) en verde y `pip-audit` sin vulnerabilidades.

---

## 2. Arquitectura y decisiones clave vigentes

- **Objetivo:** Escribir texto en una ventana local (`960x750` fijo sin scroll externo) o hablar por tu micrófono físico mezclado y que salga por **VB-Cable** (`CABLE Input` → `CABLE Output`).
- **Portabilidad y RVC opcional:** El `.exe` base pesa ~48 MB (Edge TTS + Piper). RVC no se incluye dentro del `.exe` (~4.5 GB); si el usuario quiere voces personalizadas, usa el instalador integrado / `instalar_rvc.bat` que instala `.venv-rvc/` dentro de la misma carpeta de VozChat.
- **Ortografía nativa:** `vozchat/ortografia.py` consulta `ISpellCheckerFactory` de Windows vía `ctypes` (0 dependencias externas) para mostrar sugerencias clicables en español.
- **Cola + Caché + Seguridad:** Caché SHA-256 en `cache/`, cola FIFO, FastAPI solo en `127.0.0.1` con token por sesión, `gitleaks` y `pip-audit` en CI.

---

## 3. Próximo a realizar

- **Revisión humana (Deo):**
  - Revisar y mergear el PR de `feature/v1.0-mezclador-micro` → `develop` y luego `develop` → `main` para liberar `v1.0.0` (con `dist\VozChat.exe`).
- **Hoja de ruta `v1.x` / futuras mejoras:**
  1. Evaluar motor Zero-Shot TTS local (`Fish Speech` / `XTTS-v2`) para clonar entonación/pausas con un clip de referencia de 5–15 s.
  2. Recordar `Tono RVC` por modelo + opción RVC solo CPU (~700–900 MB).
  3. Bot de Discord, más idiomas, modo celular en red local, experimento modo directo (APO).

---

## 4. Registro cronológico de cambios

### [2026-12-05] Iteración v1.0 — Mezclador de micrófono + TTS hacia VB-Cable
- **Qué se hizo:**
  - Se creó `vozchat/audio/mezclador.py` (`MezcladorMicrofono`) y `listar_dispositivos_entrada` en `vozchat/audio/dispositivos.py`.
  - Integrado en `cola.py`, `diagnostico.py`, `servidor.py` (`GET /api/microfono/nivel`), `__main__.py` (`960x750`) y UI (`select-microfono`, `btn-silenciar-micro`, altímetro de nivel en vivo y retirada de `Velocidad`).
  - Validación final: 56/56 `pytest`, `pip-audit` limpio, prueba real en vivo aprobada por Deo y `dist/VozChat.exe` compilado (~48.2 MB).
- **Retrospectiva:** Un `blocksize=512` con `latency="low"` y `maxlen=2` causaba microcortes en DirectSound/MME; estabilizar a `1024` frames + `latency=0.06` y tope de ~120 ms dejó el audio continuo y sin retraso perceptible.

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
