# VozChat

🌐 **Language:** **English** | [Español](README.es.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/JCarvajalLab/VozChat/actions/workflows/ci.yml/badge.svg)](https://github.com/JCarvajalLab/VozChat/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/Release-v1.5.0-6366f1.svg)](https://github.com/JCarvajalLab/VozChat/releases)

**Type text in a modern local desktop window — or mix your real microphone live — and speak through the VB-Cable virtual microphone or your PC speakers.**  
Built for Discord, games, voice calls, and **everyday accessibility** — helping people who are mute, have speech difficulties, or are temporarily unable to speak communicate naturally. 100% free, local, and open source.

![VozChat Interface Preview](docs/img/vozchat-preview.png)

> **Current version:** [`v1.5.0`](https://github.com/JCarvajalLab/VozChat/releases) — See [`docs/INSTALACION.md`](docs/INSTALACION.md) for the step-by-step setup guide, or check [`docs/HISTORIAL.md`](docs/HISTORIAL.md), [`CHANGELOG.md`](CHANGELOG.md), and [`docs/PLAN.md`](docs/PLAN.md).

## Download

- **Windows Installer (Recommended — 64-bit):** [`VozChat-Setup.exe` (`v1.5.0`)](https://github.com/JCarvajalLab/VozChat/releases/latest)
  - Installs to `C:\VozChat\`, includes **offline voice dictation (`faster-whisper` CPU)** automatically with a live install log (no CMD window), auto-detects RAM & NVIDIA GPU to pre-select **Qwen3-TTS** when compatible (≥ 4 GB VRAM), includes **Repair / Uninstall** maintenance mode, and supports **2-click updates**.
- **Portable Executable (No install):** [`VozChat.exe` (`v1.5.0`, ~46.5 MB)](https://github.com/JCarvajalLab/VozChat/releases/latest)
- **Release notes & all assets:** [GitHub Releases](https://github.com/JCarvajalLab/VozChat/releases)

1. Run **`VozChat-Setup.exe`** (or place `VozChat.exe` in its own folder like `C:\VozChat\`).
2. Install **[VB-Cable](https://vb-audio.com/Cable/)** (requires administrator & reboot).
3. Open **VozChat** and select **`CABLE Output`** as your microphone in Discord or your game (press **`?`** in the top bar anytime for the 3-step quick guide).

---

## Architecture & How It Works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/arquitectura-en-dark.png">
  <img alt="VozChat Local Architecture" src="docs/img/arquitectura-en.png">
</picture>

*Diagram built with [stack-diagram](https://github.com/caru-ini/stack-diagram) (icons: svgl / devicon / Lucide).*

1. Type a message in **VozChat** (or enable **My microphone** to mix your real mic live) and press **Enter** (or use `Ctrl+Shift+Space` to bring the window to the front, `Esc` to stop playback).
2. In the **TTS** tab, the local server (`127.0.0.1`) normalizes audio loudness across voices and synthesizes speech using **Edge TTS** (online, grouped by country) or **Piper** (offline fallback).
3. *(Optional)* In the **Qwen3** tab, select any short clip in `voces/` and **Qwen3-TTS 0.6B** (`.venv-qwen`) clones that voice locally on NVIDIA GPU (`faster-qwen3-tts` with CUDA Graphs or Standard mode based on your detected VRAM `0–12 GB`). Switching back to **TTS** frees GPU VRAM automatically.
4. The mixer routes both TTS and your physical mic (with an independent **Mute mic** button, live VU meter, and real-time perceptual volume) to **CABLE Input** (VB-Cable) and out through **CABLE Output** for Discord or games.
5. **Free Update Check:** On startup, VozChat checks GitHub Releases API non-blockingly and notifies you in-app (and in **Status**) when a newer version is available.

> [!NOTE]
> **How Qwen3-TTS voice cloning works:**  
> Drop any clean **3–15 s** `.wav` or `.mp3` clip into `voces/`. Optionally, click **Add clip text** in the **Qwen3** tab to save the exact transcript (`.txt`), improving accent and intonation on longer sentences (ultra-short phrases stay on audio-only mode to prevent hallucinations).

---

## Requirements & Disk Space

VozChat separates the base app from optional GPU voice cloning (**Qwen3-TTS**) so it stays lightweight if you only need standard TTS + mic mixing:

### Base App (`VozChat-Setup.exe` / `VozChat.exe` — no Python required)
| Component | Requirement | Disk Space |
|---|---|---|
| **Operating System** | Windows 10 / 11 (64-bit) | — |
| **VozChat base (`VozChat.exe`)** | Edge TTS + Piper + Mixer + WebView | **~48 MB** |
| **Virtual Audio ([VB-Cable](https://vb-audio.com/Cable/))** | Requires administrator & reboot on install | **~10 MB** |
| **Local audio cache (`cache/`)** | Optional, speeds up repeated phrases | **~50–100 MB** |
| **Minimum total (without Qwen3)** | — | **~150 MB free** |

### Optional: Zero-Shot Voice Cloning with Qwen3-TTS 0.6B
| Component | Requirement | Disk Space |
|---|---|---|
| **Qwen3 environment (`.venv-qwen`)** | NVIDIA GPU (4+ GB VRAM Standard, 6+ GB Fast CUDA Graphs), installed from **Setup** or **Status** tab | **~4–5 GB** |
| **Qwen3-TTS-12Hz-0.6B-Base weights** | Downloaded once automatically into Hugging Face cache | **~2.5 GB** |
| **Reference clips in `voces/`** | Short `.wav` / `.mp3` clips (3–15 s) + optional `.txt` | **< 5 MB each** |
| **Recommended total (with Qwen3)** | — | **~7.5–8 GB free** |

### Running from Source (Developers)
- **Python:** 3.11 and Git
- **Dependencies:** `pip install -r requirements.txt` (~150 MB extra in `.venv`)

---

## Key Features & Shortcuts

- **Instant speech, Preview & progress bar:** `Enter` speaks; click **Preview (`Probar`)** to hear only on your PC headphones/speakers (never VB-Cable) while warming the cache; `Shift+Enter` inserts a new line; `Esc` stops playback/synthesis immediately.
- **Offline voice dictation (`Alt+D`):** Click **Dictate** (or press `Alt+D`) to transcribe speech locally in CPU (`faster-whisper small`) with live preview, natural pauses, gamer vocabulary + your personal dictionary boost, and an optional **Speak when dictation finishes** toggle in Settings.
- **Qwen3 Auto-transcribe:** One-click **Auto-transcribe** button fills a cloned voice clip's `.txt` transcript (ICL mode) using local Whisper.
- **Global hotkey & Settings (`⚙️`):** `Ctrl+Shift+Space` focuses VozChat from any game/app; frameless `980×780` window with Always-on-Top toggle, ES/EN language switch, pronunciation dictionary, cache cleanup, and `?` 3-step Quick Guide.
- **Live perceptual volume & normalization:** Balances loudness across all voices and adjusts volume in real time on both **VB-Cable** and **Monitor (Headphones)**.
- **Native spellchecker:** offline Spanish suggestion bar (`Windows ISpellChecker`) with one-click fixes or **Fix all**.
- **Quick phrases & history:** horizontal quick-phrase chips (`Click` speaks immediately, `Shift+Click` loads into input) with edit/reset controls, plus clickable history that loads back into the input box.
- **Everyday accessibility & AAC:** Use the lightweight base app (~48 MB, no GPU required) as a free speech aid for mute users, aphonia, or speech difficulties — both in calls (`VB-Cable`) and in person through your PC speakers (**Monitor**).
- **Live Mic + TTS Mixer:** Speak on your real mic and type in the same channel (`CABLE Input`), with an independent **Mute mic** toggle and live VU meter (automatically guarded if VB-Cable is missing).

---

## Roadmap

- **v0.1 – v0.5:** Text → Edge TTS → VB-Cable, `pywebview` UI, quick phrases, Piper offline, portable `VozChat.exe`, native spellchecker. ✅
- **v1.0 — Live Mic Mixer + Qwen3-TTS:** Real mic + TTS mixer, mute-mic toggle, VU meter, 3-tab UI, and Qwen3-TTS 0.6B cloning. ✅
- **v1.1 — Accelerated Qwen3 + VRAM Selector:** `faster-qwen3-tts` (CUDA Graphs), `0–12 GB` VRAM bar & engine cards, real synthesis cancelation. ✅
- **v1.2 – v1.2.1 — UI Redesign & Accessibility (`37/40`):** Official icon/logo, local fonts, frameless `980×780` window, Settings modal, live perceptual volume + normalization, `?` Quick Guide, country-grouped voices. ✅
- **v1.3 — Windows Installer & Free Updates (`v1.3.0`):** `VozChat-Setup.exe` (2-click updates, uninstaller, standalone Qwen3 setup) + non-blocking GitHub Releases update check. ✅
- **v1.4 — Dictionary, ES/EN UI & Portable `uv` (`v1.4.0`):** Editable pronunciation dictionary, full ES/EN interface & voice filter, portable Python 3.11 via `uv.exe`. ✅
- **v1.5 — Offline Dictation, Local Preview & Smart Installer (`v1.5.0`):** `faster-whisper` dictation (`Alt+D`, live preview, auto-speak toggle), local-only **Preview** button with shared cache, Qwen3 **Auto-transcribe**, GPU/RAM detection + live install log + Repair/Uninstall mode in `VozChat-Setup.exe`. ✅
- **Upcoming Phases:** Soundboard with hotkeys/profiles, compact floating mode, and GitHub Pages site.

---

## Security

- The local FastAPI server listens exclusively on `127.0.0.1` and protects endpoints with a per-session random token (`X-VozChat-Token`).
- See [`SECURITY.md`](SECURITY.md) for vulnerability reporting guidelines.

---

## License

Distributed under the **MIT** License. See [`LICENSE`](LICENSE) for details.
