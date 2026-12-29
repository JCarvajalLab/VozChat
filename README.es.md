# VozChat

🌐 **Idioma:** [English](README.md) | **Español**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/JCarvajalLab/VozChat/actions/workflows/ci.yml/badge.svg)](https://github.com/JCarvajalLab/VozChat/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/Release-v1.5.0-6366f1.svg)](https://github.com/JCarvajalLab/VozChat/releases)

**Escribe texto en una ventana local moderna — o mezcla tu micrófono real en vivo — y reprodúcelo por el micrófono virtual VB-Cable o los altavoces del PC.**  
Ideal para comunicarte en Discord, juegos, videollamadas y como **herramienta gratuita de accesibilidad** para personas mudas, con afonía o dificultades del habla. 100% gratuito, local y open source.

![Vista previa de VozChat](docs/img/vozchat-preview.png)

> **Versión actual:** [`v1.5.0`](https://github.com/JCarvajalLab/VozChat/releases) — Consulta la guía paso a paso en [`docs/INSTALACION.md`](docs/INSTALACION.md), o revisa [`docs/HISTORIAL.md`](docs/HISTORIAL.md), [`CHANGELOG.md`](CHANGELOG.md) y [`docs/PLAN.md`](docs/PLAN.md).

## Descarga

- **Instalador Windows (Recomendado — 64 bits):** [`VozChat-Setup.exe` (`v1.5.0`)](https://github.com/JCarvajalLab/VozChat/releases/latest)
  - Instala en `C:\VozChat\`, incluye **dictado por voz offline (`faster-whisper` CPU)** con registro de instalación en vivo (sin ventana negra de CMD), detecta RAM y GPU NVIDIA para pre-marcar **Qwen3-TTS** si es compatible (≥ 4 GB VRAM), incluye modo **Reparar / Desinstalar** y permite **actualizar en 2 clics**.
- **Ejecutable portable (sin instalar):** [`VozChat.exe` (`v1.5.0`, ~46.5 MB)](https://github.com/JCarvajalLab/VozChat/releases/latest)
- **Notas de la versión y archivos:** [GitHub Releases](https://github.com/JCarvajalLab/VozChat/releases)

1. Ejecuta **`VozChat-Setup.exe`** (o guarda `VozChat.exe` en una carpeta propia como `C:\VozChat\`).
2. Instala **[VB-Cable](https://vb-audio.com/Cable/)** (requiere administrador y reinicio).
3. Abre **VozChat** y selecciona **`CABLE Output`** como micrófono en Discord o tu juego (pulsa **`?`** arriba en cualquier momento para ver la guía rápida de 3 pasos).

---

## Arquitectura y cómo funciona

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/arquitectura-dark.png">
  <img alt="Arquitectura local de VozChat" src="docs/img/arquitectura.png">
</picture>

*Diagrama generado con [stack-diagram](https://github.com/caru-ini/stack-diagram) (íconos: svgl / devicon / Lucide).*

1. Escribes una frase en **VozChat** (o activas **Mi micrófono** para mezclar tu micro real en vivo) y presionas **Enter** (o usas `Ctrl+Shift+Espacio` para traer la ventana al frente y `Esc` para detener).
2. En la pestaña **TTS**, el servidor local (`127.0.0.1`) normaliza el volumen base entre voces y genera la voz con **Edge TTS** (online, ordenada por país) o **Piper** (respaldo offline).
3. *(Opcional)* En la pestaña **Qwen3**, eliges un clip corto en `voces/` y **Qwen3-TTS 0.6B** (`.venv-qwen`) clona esa voz en GPU NVIDIA (`faster-qwen3-tts` con CUDA Graphs o modo Estándar según tu barra de VRAM `0–12 GB`). Al volver a **TTS**, libera la VRAM automáticamente.
4. El mezclador envía tanto la voz generada como tu micrófono (con botón **Silenciar micro**, altímetro en vivo y volumen perceptual en tiempo real) a **CABLE Input** (VB-Cable) y sale por **CABLE Output** hacia Discord o juegos.
5. **Aviso gratuito de actualizaciones:** al iniciar, VozChat consulta GitHub Releases en segundo plano sin bloquear y te avisa arriba (y en **Estado**) cuando haya una versión nueva.

> [!NOTE]
> **Cómo funciona la clonación de voz con Qwen3-TTS:**  
> Coloca cualquier clip limpio de **3–15 s** (`.wav` o `.mp3`) dentro de `voces/`. Opcionalmente, pulsa **Agregar texto del clip** en la pestaña **Qwen3** para guardar su transcripción exacta (`.txt`) y mejorar mucho el acento en frases largas (en palabras sueltas usa automáticamente modo solo audio para evitar alucinaciones).

---

## Requisitos y espacio en disco

VozChat separa la aplicación base de la clonación en GPU (**Qwen3-TTS**) para que siga siendo liviano si solo necesitas TTS estándar + mezclador de micrófono:

### Aplicación base (`VozChat-Setup.exe` / `VozChat.exe` — sin Python)
| Componente | Requisito | Espacio en disco |
|---|---|---|
| **Sistema operativo** | Windows 10 / 11 (64 bits) | — |
| **VozChat base (`VozChat.exe`)** | Edge TTS + Piper + Mezclador + WebView | **~48 MB** |
| **Audio virtual ([VB-Cable](https://vb-audio.com/Cable/))** | Requiere administrador y reinicio al instalar | **~10 MB** |
| **Caché de audio local (`cache/`)** | Opcional, reutiliza frases repetidas | **~50–100 MB** |
| **Total mínimo (sin Qwen3)** | — | **~150 MB libres** |

### Opcional: clonación de voz con Qwen3-TTS 0.6B
| Componente | Requisito | Espacio en disco |
|---|---|---|
| **Entorno Qwen3 (`.venv-qwen`)** | GPU NVIDIA (4+ GB VRAM Estándar, 6+ GB Rápido CUDA Graphs), instalable desde el Setup o **Estado** | **~4–5 GB** |
| **Modelo Qwen3-TTS-12Hz-0.6B-Base** | Se descarga una sola vez en caché de Hugging Face | **~2.5 GB** |
| **Clips en `voces/`** | Audios cortos `.wav` / `.mp3` (3–15 s) + `.txt` opcional | **< 5 MB c/u** |
| **Total recomendado (con Qwen3)** | — | **~7.5–8 GB libres** |

### Para ejecutar desde código fuente (desarrolladores)
- **Python:** 3.11 y Git
- **Dependencias:** `pip install -r requirements.txt` (~150 MB adicionales en `.venv`)

---

## Funciones principales y atajos

- **Hablar al instante, Probar en PC y barra de progreso:** `Enter` habla; pulsa **Probar** para escuchar la frase solo en tus audífonos/parlantes (sin salir por VB-Cable) calentando la caché SHA-256; `Shift+Enter` inserta salto de línea; `Esc` detiene al instante.
- **Dictado por voz offline (`Alt+D`):** Pulsa **Dictar** (o `Alt+D`) para transcribir en local por CPU (`faster-whisper small`) con vista previa en vivo, pausas naturales, vocabulario gamer + tu diccionario personal y opción **Hablar al terminar de dictar** en Configuración.
- **Auto-transcribir en Qwen3:** Botón **Auto-transcribir** para generar en 1 clic el `.txt` ICL de un clip `.wav`/`.mp3` usando Whisper local.
- **Atajo global y Configuración (`⚙️`):** `Ctrl+Shift+Espacio` enfoca VozChat desde cualquier juego/app; ventana sin marco (`980×780`) con **Siempre en primer plano**, idioma ES/EN, diccionario de pronunciación, limpiar caché y botón **`?`** de Guía rápida.
- **Volumen en vivo y normalización:** equilibra la sonoridad entre todas las voces y permite subir/bajar el volumen en vivo tanto en **VB-Cable** como en **Escucharme (audífonos)**.
- **Corrector ortográfico nativo:** barra de sugerencias en español sin conexión (`ISpellChecker` de Windows) con clic por palabra o **Corregir todo**.
- **Frases rápidas e historial:** fila con desplazamiento (`Clic` habla al instante, `Shift+Clic` carga en la caja), editor/restablecer, e historial clicable para recargar y editar antes de hablar.
- **Accesibilidad y comunicación diaria:** usa la versión base (~48 MB, sin GPU) como apoyo gratuito para personas mudas, con afonía o dificultades del habla, tanto en llamadas (`VB-Cable`) como en persona por los altavoces (**Escucharme**).
- **Mezclador de micrófono + TTS:** habla por tu micro real y escribe por el mismo canal (`CABLE Input`), con botón **Silenciar micro** y altímetro en vivo (se deshabilita automáticamente si falta VB-Cable).

---

## Hoja de ruta

- **v0.1 – v0.5:** Texto → Edge TTS → VB-Cable, ventana `pywebview`, frases rápidas, Piper offline, `VozChat.exe` portable, corrector nativo. ✅
- **v1.0 — Mezclador en vivo + Qwen3-TTS:** Mezcla micrófono + TTS, silenciar micro, altímetro en vivo, interfaz de 3 pestañas y clonación Qwen3-TTS 0.6B. ✅
- **v1.1 — Qwen3 acelerado + Selector VRAM:** `faster-qwen3-tts` (CUDA Graphs), barra VRAM `0–12 GB` y tarjetas por motor, cancelación real de síntesis. ✅
- **v1.2 – v1.2.1 — Rediseño UI y Accesibilidad (`37/40`):** Icono/logo oficial, fuentes locales, ventana `980×780` sin marco, menú Configuración, volumen perceptual en vivo y normalización, guía `?`, voces por país. ✅
- **v1.3 — Instalador Windows y Actualizaciones (`v1.3.0`):** `VozChat-Setup.exe` (actualización en 2 clics, desinstalador, instalación Qwen3 sin Python previo) + aviso gratuito vía GitHub Releases. ✅
- **v1.4 — Diccionario, idioma ES/EN y `uv` portátil (`v1.4.0`):** Diccionario editable de pronunciación, interfaz completa ES/EN + filtro multiidioma y Python 3.11 portátil vía `uv.exe`. ✅
- **v1.5 — Dictado offline, Probar local e Instalador inteligente (`v1.5.0`):** Dictado `faster-whisper` (`Alt+D`, vista previa en vivo, hablar al terminar), botón **Probar** solo en PC con caché compartida, **Auto-transcribir** clip en Qwen3, detección GPU/RAM + log en vivo + modo Reparar/Desinstalar en `VozChat-Setup.exe`. ✅
- **Próximas fases:** Panel de sonidos (Soundboard) con hotkeys/perfiles, modo compacto y web en GitHub Pages.

---

## Seguridad

- El servidor local escucha únicamente en `127.0.0.1` con autenticación por token aleatorio de sesión (`X-VozChat-Token`).
- Revisa [`SECURITY.md`](SECURITY.md) para reportar vulnerabilidades.

---

## Licencia

Distribuido bajo la licencia **MIT**. Consulta [`LICENSE`](LICENSE) para más detalles.
