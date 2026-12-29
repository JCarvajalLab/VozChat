# Changelog — VozChat

Todos los cambios notables de este proyecto se documentarán en este archivo.
El formato se basa en [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y este proyecto sigue [Semantic Versioning](https://semver.org/lang/es/).

## [Unreleased]

## [1.5.0] - 2026-12-28

### Added
- **Dictado por voz offline con `faster-whisper` (`vozchat/audio/_whisper_worker.py`, `vozchat/audio/dictado.py`, `vozchat/rutas.py`):**
  - Entorno aislado `.venv-whisper` (CPU `int8`, modelo `small`) con worker persistente, segmentación por pausas (VAD RMS), puntuación automática ES/EN y tap de audio en `MezcladorMicrofono` para silenciar temporalmente el micrófono real hacia VB-Cable mientras se dicta.
  - Botón **Dictar** junto a la caja de texto y fila **Dictado por voz (Whisper)** en **Estado** (con botón **Instalar dictado** + barra de progreso solo si falta en modo portable).
  - Endpoints autenticados: `/api/dictado/estado`, `/api/dictado/iniciar`, `/api/dictado/detener`, `/api/dictado/instalar`, `/api/dictado/cancelar-instalacion`, `/api/dictado/progreso` y `/api/dictado/desinstalar`.
  - Boost de vocabulario gamer y términos de `diccionario.json` en `initial_prompt`, preservando pausas naturales (`min_silence_duration_ms=1200`), vista previa en vivo (`beam_size=1`) con pasada final (`beam_size=2`) y blindaje UTF-8/ASCII.
- **Instalador Windows inteligente (`scripts/vozchat.iss`, `instalar_dictado.bat`, `scripts/compilar_exe.ps1`, `VozChat.spec`):**
  - Dictado por voz offline instalado de forma **obligatoria** priorizando `uv.exe` portátil (Python 3.11 aislado e idempotente).
  - Modo mantenimiento al detectar una instalación previa: elegir entre **Actualizar / Reparar** o **Desinstalar VozChat**.
  - Detección automática de RAM del equipo (`GlobalMemoryStatusEx`) y GPU NVIDIA (`nvidia-smi`) para pre-marcar **Qwen3-TTS** solo cuando hay `>= 4 GB VRAM`.
  - Requisitos mínimos de RAM, VRAM e **internet requerido** visibles en la bienvenida del asistente.
  - Registro en vivo (`TNewMemo`) y barra de progreso real por etapas (`0%–100%`) sin mostrar ventana negra de CMD.
- **Previsualización local, Auto-transcripción Qwen3 y atajos (`vozchat/servidor.py`, `vozchat/audio/dictado.py`, `vozchat/web/`, `vozchat/__init__.py`):**
  - Versión actualizada a `1.5.0` y documentación actualizada (`README.md`, `README.es.md`, guía rápida `?`).
  - Botón **Probar** (`POST /api/previsualizar`) para escuchar la frase solo en audífonos/parlantes locales (nunca por VB-Cable) sin ensuciar el historial y calentando la caché SHA-256 para `Hablar ↵`.
  - Botón **Auto-transcribir** en **Qwen3** (`POST /api/qwen/auto-transcribir`) para generar el `.txt` ICL de un clip `.wav`/`.mp3` usando Whisper local.
  - Atajo `Alt+D` para iniciar/detener dictado y switch persistente **Hablar al terminar de dictar** en **Configuración**.
  - Mensajes limpios en **Estado** sin rutas largas ni texto de GPU duplicado.
  - Suite ampliada a **85 pruebas (`pytest`)** en verde y `pip-audit` limpio.

## [1.4.0] - 2026-12-10

### Added
- **Diccionario de pronunciación personal (`vozchat/diccionario.py`, `vozchat/servidor.py`, `vozchat/web/`):**
  - Reglas editables persistidas en `diccionario.json` (`gg → yiyi`, `wtf → what the fuck`, `afk → a efe ka`, `brb → ya vuelvo`) aplicadas automáticamente al sintetizar sin alterar el historial.
  - Modal en **Configuración** con lista visible `Reglas activas (N)`, alta, eliminación y restablecimiento.
- **Idioma de interfaz Español / English y filtro multiidioma (`vozchat/tts/edge.py`, `vozchat/diagnostico.py`, `vozchat/tts/qwen.py`, `vozchat/web/`):**
  - Traducción completa de la interfaz, modales, guía rápida, tarjetas de GPU/VRAM y diagnóstico de **Estado** entre `Español` y `English` con persistencia en `preferencias.json`.
  - Filtro de voces junto a **Voz base** (`Español`, `English`, `Multilingual`, `日本語`, `Português`, `Français`, `Todos`/`All`).
- **Python 3.11 portátil con `uv` (`vozchat/servidor.py`, `scripts/vozchat.iss`, `scripts/compilar_exe.ps1`, `instalar_qwen.bat`):**
  - Detección de Python real ignorando el alias `WindowsApps\python.EXE` (código `9009`), inclusión de `.tools\uv.exe` en `VozChat-Setup.exe` y descarga automática de `uv.exe` en la versión portable al instalar Qwen3.
  - Suite ampliada a **71 pruebas (`pytest`)** en verde y `pip-audit` limpio.

## [1.3.0] - 2026-12-09

### Added
- **Instalador Windows (`scripts/vozchat.iss`, `instalar_qwen.bat`, `scripts/compilar_exe.ps1`):**
  - Generación de `dist/VozChat-Setup.exe` con Inno Setup 6 en español (ruta por defecto `C:\VozChat`, acceso directo en Escritorio/Menú Inicio y desinstalador completo que consulta si conservar o eliminar `voces/`).
  - Cierre y reinicio automático al actualizar sobre una instalación previa (`CloseApplications=yes`, `RestartApplications=yes`).
  - Casilla opcional para instalar **Qwen3-TTS** al finalizar sin requerir Python preinstalado (`uv` portátil con Python 3.11 + PyTorch CUDA + `faster-qwen3-tts`).
- **Aviso gratuito de actualizaciones (`vozchat/actualizaciones.py`, `vozchat/servidor.py`, `vozchat/web/`):**
  - Consulta no bloqueante a la API pública de GitHub Releases (`GET /api/sistema/actualizacion`) mostrando banner superior (`Descargar` / `Más tarde`) y tarjeta fija en **Estado**.
  - Validación de versión mínima de `.venv-qwen` y botón **Actualizar Qwen3** / **Última versión** (`POST /api/qwen/actualizar`) desde **Estado**, más etiqueta de versión (`v1.3.0`) en **Configuración**.
  - Suite ampliada a **65 pruebas (`pytest`)** en verde y `pip-audit` limpio.

## [1.2.1] - 2026-12-09

### Added
- **Guía rápida y accesibilidad (`vozchat/web/`):**
  - Botón `?` en barra superior con modal de Guía rápida de 3 pasos (`CABLE Output` en Discord, `Enter` / `Shift+Clic` y atajos `Ctrl+Shift+Espacio` / `Esc`).
  - Foco seguro en **Cancelar** para modales de peligro, focus trap con `Tab` en modales, `:focus-visible` en interruptor *Siempre en primer plano*, `role="tablist"` / `role="tab"` con flechas `←`/`→` y `role="progressbar"`.
  - Botones `‹`/`›` en frases rápidas al desbordar horizontalmente y `Shift+Clic` para cargar frase en la caja sin reproducirla.
- **Audio normalizado y volumen en vivo (`vozchat/audio/`, `vozchat/cola.py`):**
  - `normalizar_audio()` equilibrando sonoridad base entre voces, curva perceptual (`nivel ** 1.7`) y ganancia por bloque en vivo (`obtener_volumen`) en VB-Cable y **Escucharme**.

### Changed
- Selector de voces ordenado alfabéticamente como `País · Nombre (código)` (ej. `México · Jorge (es-MX)`).
- Barra de progreso vuelve automáticamente a `Listo para hablar` (`0% · 0.0 s`) tras `1.8 s` de completar, `Detener` se deshabilita en reposo, `#badge-cola` permanece visible mientras hay pendientes, contador estable en 1 línea con aviso amarillo/rojo y `#feedback-msg` de hasta 2 líneas.
- `modal-config` agrupado en *Comportamiento* y *Archivos y mantenimiento* (sin selector de idioma deshabilitado ni *Restablecer* duplicado), confirmación modal unificada al desinstalar Qwen3 y guía directa hacia `Abrir` si no hay clips en `voces/`.
- Suite ampliada a **60 pruebas (`pytest`)** en verde y auditoría Impeccable Critique subida de `26/40` a **`37/40 (92.5%)`**.

## [1.2.0] - 2026-12-08

### Added
- **Identidad visual y logo oficial (`vozchat/assets/vozchat.ico`, `vozchat/web/logo.png`, `VozChat.spec`):**
  - Nuevo isotipo oficial (monograma V con onda sonora) en formato multi-resolución `.ico` embebido en `VozChat.exe` y en la cabecera/favicon web.
  - Tipografía moderna local empaquetada sin dependencias externas (`Space Grotesk` para títulos y `Plus Jakarta Sans` para cuerpo y controles, `.woff2` en `vozchat/web/fonts/`).
- **Ventana sin marco y menú de Configuración (`vozchat/__main__.py`, `vozchat/servidor.py`, `vozchat/cache.py`):**
  - Ventana `980×780` sin barra nativa de Windows (`frameless=True`) con arrastre desde toda la franja superior (`pywebview-drag-region`), botones **Minimizar (`—`)**, **Configuración (`⚙️`)** y **Cerrar (`✕`)** con confirmación modal (`"¿Cerrar VozChat?"`).
  - Modal de **Configuración** (`#modal-config`) con interruptor **Siempre en primer plano**, selector **Idioma** *(próximamente)*, atajo global, acceso a `voces/`, **Limpiar caché** (`POST /api/cache/limpiar`), **Minimizar** y **Salir de VozChat** directo (`POST /api/sistema/salir`).
- **Detección de GPU no compatible (`vozchat/tts/qwen.py`):**
  - `_detectar_gpu_no_nvidia()` consulta `Win32_VideoController` cuando falta `nvidia-smi` para mostrar el nombre de GPUs AMD/Intel como no compatibles con NVIDIA CUDA.

### Changed
- **Rediseño UX/UI completo (`vozchat/web/`):**
  - Paleta obsidiana profunda con acentos índigo y esmeralda-teal, iconos SVG consistentes en pestañas/botones/motores, selects con chevron propio, slider de volumen estilizado, scrollbars finos y pulso vivo en la barra de progreso.
  - Pestaña **Estado** reorganizada sin doble caja exterior (2 columnas limpias con puntos de estado luminosos, bloque Qwen3 a lo ancho abajo y animación punto por punto al pulsar **Revisar de nuevo**).
  - En la pestaña **Qwen3** sin instalar, se muestran la información y el aviso superior con **Ir a Estado**, deshabilitando el resto de controles de escritura/audio hasta instalarlo.
  - Alineación exacta de bordes inferiores entre la columna izquierda y el **Historial** (`flex: 1` en `.composer-card`), y ocultamiento del banner rojo duplicado dentro de la vista **Estado**.
  - Suite ampliada a **57 pruebas (`pytest`)** en verde y verificación visual con subagente `browser` a `980×780`.

## [1.1.0] - 2026-12-08

### Added
- **Aceleración Qwen3-TTS y selector por VRAM (`vozchat/tts/qwen.py`, `vozchat/tts/_qwen_worker.py`, `instalar_qwen.bat`):**
  - Integración de `faster-qwen3-tts` (CUDA Graphs) con modo dual `--engine faster` / `--engine standard` en `.venv-qwen` y precalentamiento en segundo plano al activar la pestaña **Qwen3**.
  - Detector de GPU NVIDIA y VRAM (`detectar_gpu_vram`, `validar_motor_qwen`) con recomendación en UI y validación en `POST /api/config`.
  - Panel visual de VRAM (`0`–`12 GB` con marcas en `3`, `4`, `6`, `8` y `12 GB`) y 3 tarjetas seleccionables (**TTS**, **Qwen3 Estándar** mín. `4 GB`, **Qwen3 Rápido** mín. `6 GB`) con bloqueo automático según VRAM disponible y modal de confirmación (`#modal-motor`).
- **Barra de progreso y cancelación real (`vozchat/servidor.py`, `vozchat/web/`):**
  - Barra fija bajo el cuadro de texto con porcentaje estimado, cronómetro en vivo y seguimiento de reproducción vía `GET /api/cola` hasta mostrar `Listo (X.X s).`.
  - Cancelación inmediata de síntesis en curso al pulsar **Detener** (`hablar_epoch` + detención de worker), descartando audio cancelado sin añadirlo a cola ni historial.

### Fixed
- Estabilidad global de `faster-qwen3-tts` (`temperature=0.45`, `top_p=0.85`, `repetition_penalty=1.1`, `non_streaming_mode=True`) para evitar alucinaciones de sílabas extra en frases cortas.
- Cierre inmediato sin bloqueos ni condiciones de carrera en `detener_worker_qwen()` (`_STATE_LOCK` + `_WORKER_EPOCH` + `to_thread.run_sync` en `servidor.py`).
- Prevención de cierre inesperado de PortAudio en `vozchat/audio/reproductor.py` usando `OutputStream` propio y `_EVENTO_DETENER` en lugar de `sd.stop()` entre hilos cuando el monitor está desactivado.
- Rechazo sin guardado en caché de audios silenciosos generados por Qwen3 (`HTTP 422`), mensaje preciso `"No hay audio reproduciéndose."` al detener en vacío, y corrección de altura/scroll en `vozchat/web/styles.css`.
- Suite ampliada a **56 pruebas (`pytest`)** en verde.

## [1.0.0] - 2026-12-07

### Added
- **v1.0 — Mezclador de micrófono + Clonación de voz Qwen3-TTS (`vozchat/audio/mezclador.py`, `vozchat/tts/qwen.py`):**
  - Captura en vivo del micrófono físico (`listar_dispositivos_entrada`, ocultando `CABLE Output`, `"Controlador primario de captura de sonido"` y wrappers de sistema) mezclada hacia `CABLE Input` junto con la voz TTS, manteniendo **Escucharme (audífonos)** sin eco.
  - Botón **Silenciar micro / Micro silenciado** en la interfaz para cortar únicamente el micrófono físico dejando pasar el texto hablado por VB-Cable.
  - Medidor visual en tiempo real (**altímetro** verde → amarillo → rojo `¡Alto!`) debajo del selector de micrófono mediante `GET /api/microfono/nivel` y fila **Puente de micrófono** en el Panel de estado.
  - Motor opcional **Qwen3-TTS 0.6B** aislado en `.venv-qwen` (`_qwen_worker.py`, `instalar_qwen.bat`, FlashAttention 2 opcional, caché de `create_voice_clone_prompt`, división de textos largos por oraciones, modo **ICL** con `.txt` editable desde la interfaz mediante `POST /api/qwen/ref-text`, y protección `x_vector_only` + `max_new_tokens` para palabras cortas).
  - Instalación/desinstalación opcional de Qwen3-TTS integrada en el Panel de estado (`/api/qwen/instalar`, `/api/qwen/progreso`, `/api/qwen/guardar-instalador`, `/api/qwen/desinstalar`).

### Changed
- Interfaz reorganizada en **3 pestañas** (**`TTS`** | **`Qwen3`** | **`Estado`**) con liberación automática de VRAM/RAM del motor inactivo al cambiar de pestaña (`POST /api/motor/modo`) y validación explícita cuando no hay clip seleccionado en `Qwen3`.
- Retirada de RVC (`rvc.py`, `_rvc_worker.py`, `instalar_rvc.bat`) y del control de **Velocidad**, estabilización del mezclador (`_BLOQUE_FRAMES = 1024`, `_LATENCIA_STREAM = 0.06`, ~120 ms máx.), con **48 pruebas automatizadas (`pytest`)** en verde y `pip-audit` limpio.

## [0.5.0] - 2026-12-05

### Added
- **v0.5 — Instalación fácil (ejecutable portable):**
  - Módulo `vozchat/rutas.py` para resolver rutas portables (`voces/`, `cache/`, `.venv-rvc/`) junto a `VozChat.exe` o en desarrollo, creando `voces/` automáticamente al iniciar.
  - Empaquetado con PyInstaller (`VozChat.spec`, `scripts/compilar_exe.ps1`) generando `dist/VozChat.exe` (~48 MB, sin consola) y `log_config=None` en `uvicorn` para modo ventana.
  - Scripts `iniciar.bat` e `instalar_rvc.bat` (instalación opcional de RVC contenida en `.venv-rvc` dentro de la misma carpeta, con descarga/instalación desde la UI, barra de progreso y desinstalación).
  - Ruta explícita de `.venv-rvc`, botón de descarga directa de VB-Cable y feedback visual de estado al pulsar **Revisar de nuevo** / **Probar sonido** en `vozchat/diagnostico.py` y el Panel de estado.
  - Corrector ortográfico nativo de Windows (`vozchat/ortografia.py`, `POST /api/ortografia`) con barra de sugerencias clicables y botón **Corregir todo**.
  - Guía de instalación paso a paso en `docs/INSTALACION.md`.

### Changed
- **Mejoras de voz RVC e interfaz:**
  - Worker persistente en GPU (`vozchat/tts/_rvc_worker.py`, `CREATE_NO_WINDOW`), soporte `RMVPE (GPU)` / `Harvest (Clásico)` / `PM (Rápido)`, `rms_mix_rate=0.25`, mejor emparejamiento `.pth` ↔ `.index` y autodetección de parámetros por modelo (con toggle **Editar manual**).
  - Voz base por defecto `es-MX-JorgeNeural`, desactivada automáticamente cuando hay un modelo RVC activo.
  - Historial clicable que además carga la frase en la caja de texto para editarla, corrección de ancho en CSS Grid (`960x720`) y simplificación de botones de voces a **Abrir** y **↻**.
  - 53 pruebas automatizadas (`pytest`) en verde y `pip-audit` sin vulnerabilidades.

## [0.4.1] - 2026-12-04

### Changed
- **Mejora visual de interfaz (`vozchat/web/`, `vozchat/__main__.py`):**
  - Rediseño moderno y compacto (`900x610` en `pywebview`, sin scroll innecesario) con paleta cálida (`#13151c` / `#1b1e28` / índigo `#6366f1` y teal `#14b8a6`).
  - Navegación por pestañas (`Escribir` / `Estado`) en la barra superior para separar el Panel de estado de la vista de escritura.
  - Ícono SVG de micrófono en marca y favicon, controles organizados y verificación visual con subagente `browser` sin errores.

## [0.4.0] - 2026-12-04

### Added
- **v0.4 — Voces personalizadas (evaluación e integración opcional RVC):**
  - Evaluación técnica y política de uso responsable en `docs/EVALUACION_RVC.md` y guía en `voces/README.md`.
  - Módulo opcional `vozchat/tts/rvc.py`: detección de modelos `.pth` + `.index` en `voces/`, detección de backend `rvc-python` / GPU CUDA y conversión de timbre con caché y ajuste de tono (`-12` a `+12` semitonos).
  - Fila `Voces personalizadas (RVC)` en el Panel de estado (`vozchat/diagnostico.py`) y selector + slider de tono en la UI (`vozchat/web/`).
  - 40 pruebas automatizadas (`pytest`) en verde.

## [0.3.0] - 2026-12-04

### Added
- **v0.3 — Comodidad:**
  - Frases rápidas editables con persistencia local (`vozchat/frases.py`, `GET/PUT /api/frases`).
  - Cola secuencial FIFO de mensajes (`vozchat/cola.py`) para evitar solapamientos al escribir rápido, con limpieza inmediata al pulsar Detener.
  - Caché de audio en memoria y disco (`vozchat/cache.py`) por SHA-256 para frases repetidas o rápidas.
  - Respaldo TTS offline con `piper-tts` (`vozchat/tts/piper.py`) cuando Edge TTS no responde y hay modelos `.onnx` en `voces/`, reflejado en amarillo en el Panel de estado.
  - Modo **Siempre visible** (`on_top`) y atajo global `Ctrl+Shift+Espacio` en Windows (`vozchat/atajos.py`) mediante `RegisterHotKey`.
  - 35 pruebas automatizadas (`pytest`) en verde.

## [0.2.0] - 2026-12-04

### Added
- **v0.2 — MVP + Panel de estado:**
  - Servidor local FastAPI en `127.0.0.1` con autenticación por token aleatorio de sesión (`X-VozChat-Token`), sin CORS abierto (`vozchat/servidor.py`).
  - Ventana propia con `pywebview` como punto de entrada por defecto en `vozchat/__main__.py` (manteniendo `--cli`, `--web`, `--texto` y `--probar`).
  - Control de velocidad (`formatear_velocidad_edge` en `vozchat/tts/edge.py`), volumen y reproducción simultánea opcional en audífonos ("escucharme") con `detener_reproduccion` inmediato (`vozchat/audio/reproductor.py`).
  - Panel de estado (`vozchat/diagnostico.py`): semáforo verde/amarillo/rojo para VB-Cable, salida configurada, motor Edge TTS, "escucharme", recordatorio de Discord y prueba de sonido con medidor de nivel.
  - Interfaz web oscura local (`vozchat/web/`) con Enter para hablar, selector de voz, velocidad, volumen, historial clicable y Panel de estado.
  - Pruebas de diagnóstico y API FastAPI (`tests/test_diagnostico.py`, `tests/test_servidor.py`) y verificación visual con subagente `browser`.

## [0.1.0] - 2026-12-04

### Added
- **v0.1 — Prueba de concepto (CLI):**
  - `requirements.txt` mínimo (`edge-tts`, `sounddevice`, `numpy`, `miniaudio`).
  - Configuración, validación de texto y limitador de tasa en `vozchat/config.py`.
  - Detección automática de `CABLE Input` (VB-Cable) y reproducción PCM en `vozchat/audio/`.
  - Motor TTS online con `edge-tts` y decodificación en memoria con `miniaudio` (`vozchat/tts/edge.py`).
  - CLI interactivo y flags (`--texto`, `--probar`, `--voz`, `--dispositivo`, `--listar-dispositivos`, `--listar-voces`) en `vozchat/__main__.py`.
  - 20 pruebas unitarias con mocks en `tests/` (`pytest`).

## [0.0.1] - 2026-12-04

### Added
- Inicialización del repositorio `JCarvajalLab/VozChat` bajo licencia MIT.
- Documentación de planificación (`docs/PLAN.md`), memoria viva (`docs/HISTORIAL.md`) y guía de agentes (`AGENTS.md`).
- Configuración base de seguridad y calidad: `.gitignore`, `.env.example`, `.gitleaks.toml`, `.pre-commit-config.yaml`, `SECURITY.md`.
- Flujos de GitHub Actions (`ci.yml`), `dependabot.yml` y plantillas de issues y pull requests.
- Skills propias en `.agents/skills/` y skills externas revisadas.
