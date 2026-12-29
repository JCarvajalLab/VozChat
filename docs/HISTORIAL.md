# Historial y Contexto Vivo — VozChat

> **Propósito:** Resumen ejecutivo actualizado del proyecto. Permite que cualquier agente o chat nuevo entienda **qué hay hecho, cómo funciona y qué sigue** sin tener que leer todo el repositorio.
> **Regla:** Leer este archivo primero antes de trabajar en cualquier mejora, y actualizarlo al planificar o cerrar cada tarea/iteración.

---

## 1. Estado actual

- **Versión actual:** `v1.5.0` (Dictado por voz offline `faster-whisper`, botón **Dictar**, tarjeta en **Estado** e instalador inteligente con detección de GPU/RAM) en rama `feature/v1.5-dictado-e-instalador`.
- **Repositorio:** `JCarvajalLab/VozChat` (público, licencia MIT, releases publicados hasta `v1.3.0`, `v1.4.0` integrado en `develop`).
- **Ramas activas:**
  - `main` (producción, contiene `v1.3.0`).
  - `develop` (integración, contiene hasta `v1.4.0`).
  - `feature/v1.5-dictado-e-instalador` (nueva iteración con Dictado Whisper e instalador inteligente).
- **Qué funciona hoy:**
  - **Puente mezclador Micrófono + TTS (`vozchat/audio/mezclador.py`):** captura micrófono físico (`listar_dispositivos_entrada`, filtrando `CABLE Output` y wrappers como `"Controlador primario de captura de sonido"`) y lo mezcla en vivo con el audio sintetizado hacia `CABLE Input` (`_BLOQUE_FRAMES = 1024`, `_LATENCIA_STREAM = 0.06`, cola acotada a ~120 ms), con botón **Silenciar micro**, altímetro en vivo (`GET /api/microfono/nivel`) y monitoreo sin eco.
  - **Clonación de voz opcional Qwen3-TTS 0.6B (`vozchat/tts/qwen.py`, `_qwen_worker.py`):** worker GPU persistente en `.venv-qwen` con soporte dual `--engine faster` (`faster-qwen3-tts` con CUDA Graphs, mín. `6 GB` VRAM, ~1–3 s por frase) y `--engine standard` (`qwen-tts`, mín. `4 GB` VRAM), precalentamiento en segundo plano, parámetros de estabilidad global (`temperature=0.45`, `top_p=0.85`, `repetition_penalty=1.1`, `non_streaming_mode=True`), caché de `create_voice_clone_prompt`, división por oraciones, modo **ICL** editable desde la UI (`POST /api/qwen/ref-text` → `.txt`), validación de VRAM (`detectar_gpu_vram`, `validar_motor_qwen`) e instalador/desinstalador desde **Estado** (`instalar_qwen.bat`).
  - **Interfaz en 3 pestañas (`TTS` | `Qwen3` | `Estado`):** ventana `980×780` sin marco (`frameless=True`) con icono oficial (`vozchat.ico`), fuentes locales `Space Grotesk` + `Plus Jakarta Sans`, menú de **Configuración (`⚙️`)** (siempre en primer plano, idioma próximamente, limpiar caché, salir directo) y **Cerrar (`✕`)** con confirmación; barra fija de progreso (`% · s`) con cancelación real, panel VRAM `0`–`12 GB` (incluyendo detección de GPUs AMD/Intel sin CUDA), animación paso a paso en **Revisar de nuevo** y bloqueo de controles en **Qwen3** cuando aún no está instalado.
  - **Ejecutable portable `dist/VozChat.exe`** (~48 MB base sin consola `960x750`), con rutas portables (`vozchat/rutas.py`: `voces/`, `cache/`, `.venv-qwen/`).
  - **Escritura, accesibilidad y diagnóstico:** barra de sugerencias ortográficas offline (`vozchat/ortografia.py`), historial que recarga la frase en la caja, botones **Abrir** / **↻**, detección en vivo al pulsar *Revisar de nuevo*, README bilingüe (`README.md` + `README.es.md`).
  - **Suite completa:** 77/77 pruebas automatizadas (`pytest`) en verde y `pip-audit` sin vulnerabilidades.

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
  - Probar `VozChat-Setup.exe` (`v1.4.0`) en PC limpio sin Python y, cuando quede validado, mergear `develop` → `main` para liberar `v1.4.0`.
- **Siguientes fases planificadas:**
  1. **Fase 3 (`v1.5.0`):** Panel de sonidos (**Soundboard**) configurable con `.mp3`/`.wav`, **hotkeys globales** (`F1`–`F6` / `Ctrl+1..4`) y **perfiles** de sonidos.
  2. **Fase 4 (`v1.6.0` / Cierre):** Prototipo de **Modo compacto / Mini-barra flotante** para evaluar en pantalla + web gratuita en **GitHub Pages** y video corto explicativo (sin distribuir clips con copyright).
- **Descartados:** soporte GPU AMD, modelos 1.7B de emociones/VoiceDesign (alto costo en rendimiento), exportar audio, borrado diario de caché y atenuación/silenciado automático de micrófono (*ducking*).

---

## 4. Registro cronológico de cambios

### [2026-12-28] Iteración v1.5.0 — Dictado offline (`faster-whisper`) e instalador inteligente
- **Qué se hizo:**
  - **Dictado por voz offline (`vozchat/audio/_whisper_worker.py`, `vozchat/audio/dictado.py`, `vozchat/rutas.py`):** worker persistente aislado en `.venv-whisper` (`faster-whisper` modelo `small`, CPU `int8`), segmentación automática por pausas (VAD RMS), énfasis conservador si se habla fuerte y reutilización de audio vía tap en `MezcladorMicrofono` (silenciando el mic real durante el dictado para evitar doble voz en Discord).
  - **API y diagnóstico (`vozchat/diagnostico.py`, `vozchat/servidor.py`):** fila **Dictado por voz (Whisper)** en **Estado** y endpoints protegidos (`/api/dictado/estado`, `iniciar`, `detener`, `instalar`, `cancelar-instalacion`, `progreso`, `desinstalar`).
  - **Interfaz web (`vozchat/web/`):** botón **Dictar** junto a la caja de texto (con pulso activo e i18n ES/EN) y botones **Instalar / Cancelar / Desinstalar** con barra de progreso en **Estado**.
  - **Instalador inteligente (`instalar_dictado.bat`, `VozChat.spec`, `scripts/compilar_exe.ps1`, `scripts/vozchat.iss`):** Dictado por voz instalado de forma obligatoria (sin botón *Desinstalar* en **Estado**, priorizando `.tools\uv.exe` con Python 3.11 aislado e idempotente), registro en vivo (`TNewMemo`) y barra `0%–100%` sin ventana CMD, aviso de internet requerida, detección automática de RAM (`GlobalMemoryStatusEx`) y GPU NVIDIA (`Sysnative\nvidia-smi.exe`) para pre-marcar/bloquear **Qwen3-TTS** (`>= 4 GB VRAM`), requisitos mínimos visibles y pantalla de mantenimiento (**Actualizar/Reparar** o **Desinstalar**).
  - **Cierre funcional `v1.5.0` (pendiente de prueba humana antes de push/PR):** `__version__ = "1.5.0"`, botón **Probar** (`POST /api/previsualizar`, salida exclusiva a audífonos/parlantes locales compartiendo caché SHA-256 sin tocar VB-Cable ni historial), **Auto-transcribir** clip `.wav`/`.mp3` en Qwen3 (`POST /api/qwen/auto-transcribir`), atajo `Alt+D` para dictar, switch persistente **Hablar al terminar de dictar** en Configuración, y `README.md` / `README.es.md` actualizados.
  - **Validación:** 85/85 `pytest` en verde, worker real `.venv-whisper` verificado (`EXIT: 0`) y `pip-audit` sin vulnerabilidades.
  - **Corrección posterior (dictado híbrido en vivo + UTF-8 + vocabulario gamer):** se blindó `stdout` JSON con `PYTHONUTF8=1` y `ensure_ascii=True`, se corrigió `_remuestrear_mono` (48 kHz), se añadió auto-ganancia, vista previa en vivo cada ~1.3 s (`beam_size=1`) con pasada final limpia (`beam_size=2`), pausas preservadas (`min_silence_duration_ms=1200`) y boost de vocabulario gamer + reglas de `diccionario.json` en `initial_prompt`.

### [2026-12-10] Iteración v1.4.0 — Diccionario personal, idiomas ES/EN, filtro multiidioma y `uv` portátil
- **Qué se hizo:**
  - **Diccionario de pronunciación (`vozchat/diccionario.py`, `vozchat/servidor.py`, `vozchat/web/`):** reglas editables persistidas en `diccionario.json` (por defecto `gg → yiyi`, `wtf → what the fuck`, `afk → a efe ka`, `brb → ya vuelvo`) aplicadas antes de sintetizar sin modificar el texto en el historial, con modal `#modal-diccionario` en **Configuración** mostrando la lista `Reglas activas (N)` y botones para agregar/eliminar/restablecer.
  - **Idioma completo ES/EN y filtro multiidioma de voces (`vozchat/tts/edge.py`, `vozchat/diagnostico.py`, `vozchat/tts/qwen.py`, `vozchat/web/`):** selector funcional `Español` / `English` en Configuración persistido en `preferencias.json` (incluyendo frases rápidas, guía rápida, modales, pestaña **Estado** y mensajes de GPU), junto con filtro rápido junto a `Voz base` (`Español`, `English`, `Multilingual`, `日本語`, `Português`, `Français`, `Todos`/`All`) e idioma dinámico (`Spanish`/`English`) para Qwen3.
  - **Python 3.11 portátil para Qwen3 sin Python previo (`vozchat/servidor.py`, `scripts/vozchat.iss`, `scripts/compilar_exe.ps1`, `instalar_qwen.bat`):** `_buscar_python_real()` ignora el alias falso `Microsoft\WindowsApps\python.EXE` (error `9009`), el instalador empaqueta `.tools\uv.exe` y la versión portable descarga `uv.exe` automáticamente con progreso visible (`3%`) antes de crear `.venv-qwen` con Python 3.11 aislado.
  - **Validación:** 71/71 `pytest` en verde y `pip-audit` sin vulnerabilidades.

### [2026-12-09] Iteración v1.3.0 — Instalador Windows (`VozChat-Setup.exe`) y aviso de actualizaciones
- **Qué se hizo:**
  - **Aviso gratuito de actualizaciones (`vozchat/actualizaciones.py`, `vozchat/servidor.py`, `vozchat/web/`):** consulta no bloqueante a GitHub Releases API (`GET /api/sistema/actualizacion`) con banner superior descartable (`Descargar` → abre Releases con validación de URL; `Más tarde` → mantiene la tarjeta visible en la parte superior de **Estado**).
  - **Actualización de Qwen3 en 1 clic:** lectura rápida de versión instalada desde `.venv-qwen/Lib/site-packages/*.dist-info/METADATA`, endpoint `POST /api/qwen/actualizar` y botón dinámico en **Estado** (`Actualizar Qwen3 (recomendado)` vs `Última versión` deshabilitado).
  - **Instalador Windows (`scripts/vozchat.iss`, `instalar_qwen.bat`, `scripts/compilar_exe.ps1`):** instalador Inno Setup 6 en español (`C:\VozChat`), acceso directo en Escritorio/Menú Inicio, cierre y reinicio automático al actualizar (`CloseApplications=yes`, `RestartApplications=yes`), desinstalador completo (pregunta si conservar o borrar `voces/`) y componente opcional para instalar **Qwen3-TTS** incluso sin Python previo (descargando `uv` portátil + Python 3.11 + PyTorch CUDA).
  - **Validación:** 65/65 `pytest` en verde, `pip-audit` sin vulnerabilidades y compilación de `dist/VozChat.exe` + `dist/VozChat-Setup.exe`.

### [2026-12-09] Iteración v1.2.1 — Volumen en vivo, normalización y mejoras UX/accesibilidad (`37/40`)
- **Qué se hizo:**
  - **Audio y volumen (`vozchat/audio/reproductor.py`, `mezclador.py`, `cola.py`, `servidor.py`):** se agregó `normalizar_audio()` (`objetivo_rms=0.14`, `pico_max=0.92`) para equilibrar la sonoridad base entre voces, curva perceptual (`nivel ** 1.7`) en `aplicar_volumen()` y ajuste de volumen en vivo por bloque (`obtener_volumen`) tanto en VB-Cable como en **Escucharme (audífonos)**.
  - **UX y accesibilidad (`vozchat/web/`):** guía rápida de 3 pasos (`?` / `#modal-ayuda`), voces ordenadas como `País · Nombre (código)`, flechas `‹`/`›` y `Shift+Clic` en frases rápidas, barra de progreso que vuelve a `0% · Listo para hablar`, `Detener` deshabilitado en reposo + atajo `Esc`, foco seguro en `Cancelar` y focus trap en modales, `:focus-visible` en switch, icono SVG en recargar clips, `modal-config` agrupado sin duplicados y limpieza de CSS residual de RVC.
  - **Verificación:** 60/60 `pytest` en verde, `pip-audit` sin vulnerabilidades, re-evaluación Impeccable Critique de `26/40` → `37/40 (92.5%)` y `0` issues en Chrome DevTools (`980×780`).

### [2026-12-08] Iteración v1.2 — Identidad visual, logo/icono, tipografía y ventana sin marco
- **Qué se hizo:**
  - Se creó el isotipo oficial (Propuesta 3) convertido a `vozchat/assets/vozchat.ico` (embebido en `VozChat.spec`) y `vozchat/web/logo.png`, junto con fuentes locales `Space Grotesk` y `Plus Jakarta Sans` (`.woff2`).
  - Se rediseñó la interfaz (`980×780`, `frameless=True`, arrastre en toda la barra superior), con iconos SVG consistentes, selects/slider estilizados, pestaña **Estado** en 2 columnas sin doble caja, animación paso a paso en **Revisar de nuevo** y bloqueo completo de controles en **Qwen3** no instalado con aviso superior.
  - Se añadió menú **Configuración (`⚙️`)** (`POST /api/cache/limpiar`, `POST /api/sistema/minimizar`, `POST /api/sistema/salir`, toggle siempre en primer plano, selector de idioma próximamente) y botón `✕` con confirmación.
  - Se añadió `_detectar_gpu_no_nvidia()` en `qwen.py` para informar GPUs AMD/Intel como no compatibles con CUDA.
  - Validación final: 57/57 `pytest` en verde, verificación visual con subagente `browser` en escenarios real, 4 GB VRAM e integrada 0 GB VRAM, y `dist/VozChat.exe` compilado.

### [2026-12-08] Iteración v1.1 — Qwen3 acelerado, selector VRAM, barra de progreso y estabilidad
- **Qué se hizo:**
  - Se integró `faster-qwen3-tts` (CUDA Graphs) con modo dual `--engine faster` / `--engine standard` en `_qwen_worker.py` y parámetros globales de estabilidad (`temperature=0.45`, `top_p=0.85`, `repetition_penalty=1.1`, `non_streaming_mode=True`).
  - Se agregó detección de GPU/VRAM (`detectar_gpu_vram`, `validar_motor_qwen`), barra visual `0`–`12 GB` y 3 tarjetas seleccionables con bloqueo por VRAM y modal de confirmación `#modal-motor`.
  - Se corrigieron bloqueos al cambiar de motor (`_STATE_LOCK` + `_WORKER_EPOCH` + `to_thread.run_sync`), se eliminó `sd.stop()` entre hilos en `reproductor.py` usando `OutputStream`, y se evitó cachear silencios de Qwen3 (`HTTP 422`).
  - Se agregó barra de progreso fija bajo el cuadro de texto con porcentaje, cronómetro, seguimiento por `GET /api/cola` y cancelación real al pulsar **Detener**.
  - Validación final: 56/56 `pytest` en verde y `dist/VozChat.exe` compilado y validado en vivo por Deo.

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
