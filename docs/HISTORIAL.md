# Historial y Contexto Vivo — VozChat

> **Propósito:** Resumen ejecutivo actualizado del proyecto. Permite que cualquier agente o chat nuevo entienda **qué hay hecho, cómo funciona y qué sigue** sin tener que leer todo el repositorio.
> **Regla:** Leer este archivo primero antes de trabajar en cualquier mejora, y actualizarlo al planificar o cerrar cada tarea/iteración.

---

## 1. Estado actual

- **Versión actual:** `v1.0.0` (Mezclador de micrófono + clonación de voz Qwen3-TTS 0.6B + interfaz de 3 pestañas) lista en `feature/v1.0-qwen3` para PR hacia `develop` y liberación a `main`.
- **Repositorio:** `JCarvajalLab/VozChat` (público, licencia MIT, releases publicados hasta `v0.5.2`).
- **Ramas activas:**
  - `main` (producción, contiene hasta `v0.5.2`).
  - `develop` (integración, contiene hasta `v0.5.2`).
  - `feature/v1.0-qwen3` (mezclador Micrófono + TTS, motor Qwen3-TTS 0.6B, 3 pestañas limpias y retirada de RVC/XTTS).
- **Qué funciona hoy:**
  - **Puente mezclador Micrófono + TTS (`vozchat/audio/mezclador.py`):** captura micrófono físico (`listar_dispositivos_entrada`, filtrando `CABLE Output` y wrappers como `"Controlador primario de captura de sonido"`) y lo mezcla en vivo con el audio sintetizado hacia `CABLE Input` (`_BLOQUE_FRAMES = 1024`, `_LATENCIA_STREAM = 0.06`, cola acotada a ~120 ms), con botón **Silenciar micro**, altímetro en vivo (`GET /api/microfono/nivel`) y monitoreo sin eco.
  - **Clonación de voz opcional Qwen3-TTS 0.6B (`vozchat/tts/qwen.py`, `_qwen_worker.py`):** worker GPU persistente en `.venv-qwen` (`FlashAttention 2.7.4` opcional o `sdpa`), caché de `create_voice_clone_prompt`, división por oraciones para textos largos, modo **ICL** editable desde la UI (`POST /api/qwen/ref-text` → `.txt`), protección contra alucinaciones en frases ultracortas (`x_vector_only` + `max_new_tokens`), e instalador/desinstalador desde el Panel de estado (`instalar_qwen.bat`).
  - **Interfaz en 3 pestañas (`TTS` | `Qwen3` | `Estado`):** libera automáticamente de VRAM/RAM los workers inactivos al cambiar de pestaña (`POST /api/motor/modo`).
  - **Ejecutable portable `dist/VozChat.exe`** (~48 MB base sin consola `960x750`), con rutas portables (`vozchat/rutas.py`: `voces/`, `cache/`, `.venv-qwen/`).
  - **Escritura, accesibilidad y diagnóstico:** barra de sugerencias ortográficas offline (`vozchat/ortografia.py`), historial que recarga la frase en la caja, botones **Abrir** / **↻**, detección en vivo al pulsar *Revisar de nuevo*, README bilingüe (`README.md` + `README.es.md`).
  - **Suite completa:** 48/48 pruebas automatizadas (`pytest`) en verde y `pip-audit` limpio.

---

## 2. Arquitectura y decisiones clave vigentes

- **Objetivo:** Escribir texto en una ventana local (`960x750` fijo sin scroll externo) o hablar por tu micrófono físico mezclado y que salga por **VB-Cable** (`CABLE Input` → `CABLE Output`).
- **Portabilidad y Qwen3 opcional:** El `.exe` base pesa ~48 MB (Edge TTS + Piper). Qwen3-TTS no se empaqueta dentro del `.exe`; quien quiera clonación por clip usa **Instalar Qwen3** en la pestaña **Estado** o `instalar_qwen.bat`, creando `.venv-qwen/` junto a `VozChat.exe`.
- **Descarte de XTTS-v2 y retirada de RVC:** En pruebas reales en español de doblaje/personajes, XTTS-v2 no mantuvo el timbre ni el acento deseado y RVC fue reemplazado por Qwen3-TTS 0.6B (más versátil al requerir solo clips cortos de 3–15 s + `.txt` opcional sin entrenar modelos `.pth`/`.index`).
- **Ortografía nativa:** `vozchat/ortografia.py` consulta `ISpellCheckerFactory` de Windows vía `ctypes` (0 dependencias externas).
- **Cola + Caché + Seguridad:** Caché SHA-256 en `cache/` (incluyendo hash del `.txt` ICL), cola FIFO, FastAPI solo en `127.0.0.1` con token por sesión, `gitleaks` y `pip-audit` en CI.

---

## 3. Próximo a realizar

- **Revisión humana (Deo):**
  - Revisar y mergear el PR de `feature/v1.0-qwen3` → `develop` y luego `develop` → `main` para liberar `v1.0.0` (con `dist\VozChat.exe`).
- **Hoja de ruta `v1.x` / futuras mejoras:**
  1. Evaluar aceleración de Qwen3-TTS con `faster-qwen3-tts` (CUDA Graphs + reproducción en streaming hacia VB-Cable para bajar la latencia por frase de ~4–10 s a ~1–3 s).
  2. Evaluar si se mantiene o descarta definitivamente `.venv-rvc` local / soporte RVC en disco.
  3. Bot de Discord, más idiomas, modo celular en red local, experimento modo directo (APO).

---

## 4. Registro cronológico de cambios

### [2026-12-07] Iteración v1.0 — Clonación Qwen3-TTS 0.6B, 3 pestañas y limpieza RVC/XTTS
- **Qué se hizo:**
  - Tras evaluar XTTS-v2 y Qwen3-TTS en GPU real (RTX 3060), se descartó XTTS-v2 (se liberaron 5.24 GB de disco) y se retiró RVC para simplificar VozChat en **3 pestañas** (`TTS` | `Qwen3` | `Estado`) con liberación de VRAM al cambiar de modo (`POST /api/motor/modo`).
  - Se implementó `vozchat/tts/qwen.py` + `_qwen_worker.py` (`Qwen3-TTS-12Hz-0.6B-Base`, `FlashAttention 2.7.4`, caché de prompt, división por oraciones, modo ICL desde la UI con botón Agregar/Editar protegido contra refrescos de foco, y modo seguro `x_vector_only` + `max_new_tokens` para palabras sueltas como `"espera"`).
  - Se filtró `"Controlador primario de captura de sonido"` en `vozchat/audio/dispositivos.py`, se reemplazó `instalar_rvc.bat` por `instalar_qwen.bat` y la fila de diagnóstico RVC por Qwen3 en `diagnostico.py` / `servidor.py`.
  - Validación final: 48/48 `pytest`, `pip-audit` limpio, `dist/VozChat.exe` compilado y validado en vivo por Deo.

### [2026-12-05] Iteración v1.0 (base) — Mezclador de micrófono + TTS hacia VB-Cable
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
