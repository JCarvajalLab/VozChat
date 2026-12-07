# VozChat

🌐 **Idioma:** [English](README.md) | **Español**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/JCarvajalLab/VozChat/actions/workflows/ci.yml/badge.svg)](https://github.com/JCarvajalLab/VozChat/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/Release-v1.0.0-6366f1.svg)](https://github.com/JCarvajalLab/VozChat/releases)

**Escribe texto en una ventana local — o mezcla tu micrófono real en vivo — y reprodúcelo por el micrófono virtual VB-Cable o los altavoces del PC.**  
Ideal para comunicarte en Discord, juegos, videollamadas y como **herramienta gratuita de accesibilidad** para personas mudas, con afonía o dificultades del habla. 100% gratuito, local y open source.

> **Versión actual:** [`v1.0.0`](https://github.com/JCarvajalLab/VozChat/releases/tag/v1.0.0) — Consulta la guía paso a paso en [`docs/INSTALACION.md`](docs/INSTALACION.md), o revisa [`docs/HISTORIAL.md`](docs/HISTORIAL.md), [`CHANGELOG.md`](CHANGELOG.md) y [`docs/PLAN.md`](docs/PLAN.md).

## Descarga

- **Descarga directa (Windows 64 bits):** [`VozChat.exe` (`v1.0.0`, ~48 MB)](https://github.com/JCarvajalLab/VozChat/releases/download/v1.0.0/VozChat.exe)
- **Notas de la versión y archivos:** [GitHub Releases — `v1.0.0`](https://github.com/JCarvajalLab/VozChat/releases/tag/v1.0.0)

1. Guarda `VozChat.exe` en una carpeta propia (ej. `C:\VozChat\`).
2. Instala **[VB-Cable](https://vb-audio.com/Cable/)** (requiere administrador y reinicio).
3. Abre `VozChat.exe` y selecciona **`CABLE Output`** como micrófono en Discord o tu juego.

---

## Arquitectura y cómo funciona

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/arquitectura-dark.png">
  <img alt="Arquitectura local de VozChat" src="docs/img/arquitectura.png">
</picture>

*Diagrama generado con [stack-diagram](https://github.com/caru-ini/stack-diagram) (íconos: svgl / devicon / Lucide).*

1. Escribes una frase en **VozChat** (o activas **Mi micrófono** para mezclar tu micro real en vivo) y presionas **Enter** (o usas `Ctrl+Shift+Espacio` para traer la ventana al frente).
2. En la pestaña **TTS**, el servidor local (`127.0.0.1`) genera la voz con **Edge TTS** (online) o **Piper** (respaldo offline).
3. *(Opcional)* En la pestaña **Qwen3**, si eliges un clip de audio corto en `voces/`, **Qwen3-TTS 0.6B** (`.venv-qwen`) clona esa voz en GPU. Al volver a **TTS**, libera la VRAM automáticamente.
4. El mezclador envía tanto la voz generada como tu micrófono (con botón **Silenciar micro** y altímetro en vivo) a **CABLE Input** (VB-Cable) y sale por **CABLE Output** hacia Discord o juegos.

> [!NOTE]
> **Cómo funciona la clonación de voz con Qwen3-TTS:**  
> Coloca cualquier clip limpio de **3–15 s** (`.wav` o `.mp3`) dentro de `voces/`. Opcionalmente, pulsa **Agregar texto del clip** en la pestaña **Qwen3** para guardar exactamente lo que dice (`.txt`): esto activa el **modo ICL** para conservar mucho mejor el acento en frases largas (en palabras sueltas como *"espera"* usa automáticamente modo solo audio para evitar alucinaciones).

---

## Requisitos y espacio en disco

VozChat separa la aplicación base de la clonación en GPU (**Qwen3-TTS**) para que siga siendo liviano si solo necesitas TTS estándar + mezclador de micrófono:

### Para usar `VozChat.exe` (usuario final — no requiere instalar Python)
| Componente | Requisito | Espacio en disco |
|---|---|---|
| **Sistema operativo** | Windows 10 / 11 (64 bits) | — |
| **VozChat base (`VozChat.exe`)** | Portable (Edge TTS + Piper + Mezclador + WebView) | **~48 MB** |
| **Audio virtual ([VB-Cable](https://vb-audio.com/Cable/))** | Requiere administrador y reinicio al instalar | **~10 MB** |
| **Caché de audio local (`cache/`)** | Opcional, reutiliza frases repetidas | **~50–100 MB** |
| **Total mínimo (sin Qwen3)** | — | **~150 MB libres** |

### Opcional: clonación de voz con Qwen3-TTS 0.6B
| Componente | Requisito | Espacio en disco |
|---|---|---|
| **Entorno Qwen3 (`.venv-qwen`)** | Python 3.11 + GPU NVIDIA (CUDA) + instalador en **Estado** (`instalar_qwen.bat`) | **~4–5 GB** |
| **Modelo Qwen3-TTS-12Hz-0.6B-Base** | Se descarga una sola vez en caché de Hugging Face | **~2.5 GB** |
| **Clips en `voces/`** | Audios cortos `.wav` / `.mp3` (3–15 s) + `.txt` opcional | **< 5 MB c/u** |
| **Total recomendado (con Qwen3)** | — | **~7.5–8 GB libres** |

### Para ejecutar desde código fuente (desarrolladores)
- **Python:** 3.11+ y Git
- **Dependencias:** `pip install -r requirements.txt` (~150 MB adicionales en `.venv`)

---

## Funciones principales y atajos

- **Hablar al instante:** `Enter` envía el texto; `Shift+Enter` inserta un salto de línea.
- **Atajo global:** `Ctrl+Shift+Espacio` enfoca la ventana de VozChat desde cualquier juego/app, y **Fijar** la mantiene siempre visible.
- **Corrector ortográfico nativo:** barra de sugerencias en español sin conexión (`ISpellChecker` de Windows) con clic por palabra o **Corregir todo**.
- **Frases rápidas e historial:** botones editables para frases frecuentes e historial clicable que repite la frase y la recarga en la caja para editarla.
- **Accesibilidad y comunicación diaria:** usa la versión base (~48 MB, sin GPU) como apoyo gratuito para personas mudas, con afonía o dificultades del habla, tanto en llamadas (`VB-Cable`) como en persona por los altavoces (**Escucharme**).
- **Mezclador de micrófono + TTS:** habla por tu micro real y escribe por el mismo canal (`CABLE Input`), con botón **Silenciar micro** independiente y altímetro de nivel en vivo.

---

## Hoja de ruta

- **Iteración 0 (Cimientos):** Repo, licencia MIT, seguridad (`gitleaks`, `pip-audit`, Dependabot), CI y skills. ✅
- **v0.1 — Prueba de concepto:** Texto → Edge TTS → `CABLE Input`. ✅
- **v0.2 — MVP + Panel de estado:** Ventana propia (`pywebview`), selector de voz, velocidad, volumen, historial, "escucharme" y diagnóstico de VB-Cable. ✅
- **v0.3 — Comodidad:** Frases rápidas, cola FIFO, caché, atajo global, siempre visible, Piper offline y tema oscuro. ✅
- **v0.4 — Voces personalizadas:** Integración opcional de RVC local (reemplazada luego por Qwen3-TTS en v1.0). ✅
- **v0.5 — Instalación fácil:** Ejecutable portable `VozChat.exe`, instalador GPU opcional, corrector ortográfico nativo y guía en [`docs/INSTALACION.md`](docs/INSTALACION.md). ✅
- **v1.0 — Mezclador en vivo + Qwen3-TTS (`v1.0.0`):** Mezcla micrófono + TTS, botón silenciar micro, altímetro en vivo, interfaz de 3 pestañas (`TTS` | `Qwen3` | `Estado`) y clonación Qwen3-TTS 0.6B con modo ICL. ✅
- **v1.x — Mejoras futuras:** Aceleración de Qwen3-TTS (`faster-qwen3-tts` con CUDA Graphs y streaming), bot de Discord, más idiomas y modo celular en red local.

---

## Seguridad

- El servidor local escucha únicamente en `127.0.0.1` con autenticación por token aleatorio de sesión (`X-VozChat-Token`).
- Revisa [`SECURITY.md`](SECURITY.md) para reportar vulnerabilidades.

---

## Licencia

Distribuido bajo la licencia **MIT**. Consulta [`LICENSE`](LICENSE) para más detalles.
