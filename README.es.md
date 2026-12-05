# VozChat

🌐 **Idioma:** [English](README.md) | **Español**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/JCarvajalLab/VozChat/actions/workflows/ci.yml/badge.svg)](https://github.com/JCarvajalLab/VozChat/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/Release-v0.5.0-6366f1.svg)](https://github.com/JCarvajalLab/VozChat/releases)

**Escribe texto en una ventana local y reprodúcelo por el micrófono virtual VB-Cable o los altavoces del PC.**  
Ideal para comunicarte en Discord, juegos, videollamadas y como **herramienta gratuita de accesibilidad** para personas mudas, con afonía o dificultades del habla. 100% gratuito, local y open source.

> **Versión actual:** [`v0.5.0`](https://github.com/JCarvajalLab/VozChat/releases/tag/v0.5.0) — Consulta la guía paso a paso en [`docs/INSTALACION.md`](docs/INSTALACION.md), o revisa [`docs/HISTORIAL.md`](docs/HISTORIAL.md), [`CHANGELOG.md`](CHANGELOG.md) y [`docs/PLAN.md`](docs/PLAN.md).

## Descarga

- **Descarga directa (Windows 64 bits):** [`VozChat.exe` (`v0.5.0`, ~46 MB)](https://github.com/JCarvajalLab/VozChat/releases/download/v0.5.0/VozChat.exe)
- **Notas de la versión y archivos:** [GitHub Releases — `v0.5.0`](https://github.com/JCarvajalLab/VozChat/releases/tag/v0.5.0)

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

1. Escribes una frase en **VozChat** y presionas **Enter** (o usas `Ctrl+Shift+Espacio` para traer la ventana al frente).
2. El servidor local (`127.0.0.1`) genera el audio base con **Edge TTS** (online) o **Piper** (respaldo offline).
3. *(Opcional)* Si eliges un modelo en `voces/`, el **RVC Worker** (`.venv-rvc`) convierte el timbre de la voz en GPU.
4. El audio se envía a **CABLE Input** (VB-Cable) y sale por **CABLE Output**, el micrófono que seleccionas en Discord o tus juegos.

> [!NOTE]
> **Cómo funciona la voz personalizada (Edge TTS + RVC):**  
> RVC no sintetiza texto por sí solo; convierte el **timbre** encima de la voz base generada por `edge-tts` (`es-MX-JorgeNeural` por defecto) o `Piper`. Por eso, **las pausas, la velocidad y la entonación provienen de esa voz base** y pueden sonar distintas a la voz original del personaje. Puedes afinar el resultado con **Tono RVC** (semitonos) y activando **Editar manual** (`RMVPE` / `Harvest` / `PM`, peso `.index` y dicción).

---

## Requisitos y espacio en disco

VozChat separa la aplicación base de las voces personalizadas (RVC) para que siga siendo liviano si solo necesitas TTS estándar:

### Para usar `VozChat.exe` (usuario final — no requiere instalar Python)
| Componente | Requisito | Espacio en disco |
|---|---|---|
| **Sistema operativo** | Windows 10 / 11 (64 bits) | — |
| **VozChat base (`VozChat.exe`)** | Portable (Edge TTS + Piper + WebView) | **~46 MB** |
| **Audio virtual ([VB-Cable](https://vb-audio.com/Cable/))** | Requiere administrador y reinicio al instalar | **~10 MB** |
| **Caché de audio local (`cache/`)** | Opcional, reutiliza frases repetidas | **~50–100 MB** |
| **Total mínimo (sin RVC)** | — | **~150 MB libres** |

### Opcional: voces personalizadas con RVC
| Componente | Requisito | Espacio en disco |
|---|---|---|
| **Entorno RVC (`.venv-rvc`)** | GPU NVIDIA (CUDA) recomendada + `instalar_rvc.bat` | **~5.85 GB** |
| **Modelos en `voces/`** | Tus archivos `.pth` + `.index` | **~60–500 MB c/u** |
| **Total recomendado (con RVC)** | — | **~6.5–7 GB libres** |

### Para ejecutar desde código fuente (desarrolladores)
- **Python:** 3.11+ y Git
- **Dependencias:** `pip install -r requirements.txt` (~150 MB adicionales en `.venv`)

---

## Funciones principales y atajos

- **Hablar al instante:** `Enter` envía el texto; `Shift+Enter` inserta un salto de línea.
- **Atajo global:** `Ctrl+Shift+Espacio` enfoca la ventana de VozChat desde cualquier juego/app, y **Fijar** la mantiene siempre visible.
- **Corrector ortográfico nativo:** barra de sugerencias en español sin conexión (`ISpellChecker` de Windows) con clic por palabra o **Corregir todo**.
- **Frases rápidas e historial:** botones editables para frases frecuentes e historial clicable que repite la frase y la recarga en la caja para editarla.
- **Accesibilidad y comunicación diaria:** usa la versión base (~46 MB, sin GPU ni RVC) como apoyo gratuito para personas mudas, con afonía o dificultades del habla, tanto en llamadas (`VB-Cable`) como en persona por los altavoces (**Escucharme**).

---

## Hoja de ruta

- **Iteración 0 (Cimientos):** Repo, licencia MIT, seguridad (`gitleaks`, `pip-audit`, Dependabot), CI y skills. ✅
- **v0.1 — Prueba de concepto:** Texto → Edge TTS → `CABLE Input`. ✅
- **v0.2 — MVP + Panel de estado:** Ventana propia (`pywebview`), selector de voz, velocidad, volumen, historial, "escucharme" y diagnóstico de VB-Cable. ✅
- **v0.3 — Comodidad:** Frases rápidas, cola FIFO, caché, atajo global, siempre visible, Piper offline y tema oscuro. ✅
- **v0.4 — Voces personalizadas:** Integración opcional de RVC local (`voces/`). ✅
- **v0.5 — Instalación fácil (`v0.5.0`):** Ejecutable portable `VozChat.exe`, instalador opcional RVC, corrector ortográfico nativo y guía en [`docs/INSTALACION.md`](docs/INSTALACION.md). ✅
- **v1.x — Mejoras futuras:** Mezclar micrófono real + texto a la vez, motor Zero-Shot TTS local (`Fish Speech` / `XTTS-v2`), bot de Discord, más idiomas y modo celular en red local.

---

## Seguridad

- El servidor local escucha únicamente en `127.0.0.1` con autenticación por token aleatorio de sesión (`X-VozChat-Token`).
- Revisa [`SECURITY.md`](SECURITY.md) para reportar vulnerabilidades.

---

## Licencia

Distribuido bajo la licencia **MIT**. Consulta [`LICENSE`](LICENSE) para más detalles.
