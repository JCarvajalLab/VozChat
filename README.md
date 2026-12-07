# VozChat

🌐 **Language:** **English** | [Español](README.es.md)

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![CI](https://github.com/JCarvajalLab/VozChat/actions/workflows/ci.yml/badge.svg)](https://github.com/JCarvajalLab/VozChat/actions/workflows/ci.yml)
[![Release](https://img.shields.io/badge/Release-v1.0.0-6366f1.svg)](https://github.com/JCarvajalLab/VozChat/releases)

**Type text in a lightweight local window — or mix your real microphone live — and speak through the VB-Cable virtual microphone or your PC speakers.**  
Built for Discord, games, voice calls, and **everyday accessibility** — helping people who are mute, have speech difficulties, or are temporarily unable to speak communicate naturally. 100% free, local, and open source.

> **Current release:** [`v1.0.0`](https://github.com/JCarvajalLab/VozChat/releases/tag/v1.0.0) — See [`docs/INSTALACION.md`](docs/INSTALACION.md) for the step-by-step setup guide, or check [`docs/HISTORIAL.md`](docs/HISTORIAL.md), [`CHANGELOG.md`](CHANGELOG.md), and [`docs/PLAN.md`](docs/PLAN.md).

## Download

- **Direct download (Windows 64-bit):** [`VozChat.exe` (`v1.0.0`, ~48 MB)](https://github.com/JCarvajalLab/VozChat/releases/download/v1.0.0/VozChat.exe)
- **Release notes & all assets:** [GitHub Releases — `v1.0.0`](https://github.com/JCarvajalLab/VozChat/releases/tag/v1.0.0)

1. Place `VozChat.exe` in its own folder (e.g. `C:\VozChat\`).
2. Install **[VB-Cable](https://vb-audio.com/Cable/)** (requires administrator & reboot).
3. Run `VozChat.exe` and select **`CABLE Output`** as your microphone in Discord or your game.

---

## Architecture & How It Works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/arquitectura-en-dark.png">
  <img alt="VozChat Local Architecture" src="docs/img/arquitectura-en.png">
</picture>

*Diagram built with [stack-diagram](https://github.com/caru-ini/stack-diagram) (icons: svgl / devicon / Lucide).*

1. Type a message in **VozChat** (or enable **My microphone** to mix your real mic live) and press **Enter** (or use `Ctrl+Shift+Space` to bring the window to the front).
2. In the **TTS** tab, the local server (`127.0.0.1`) synthesizes speech using **Edge TTS** (online) or **Piper** (offline fallback).
3. *(Optional)* In the **Qwen3** tab, if you select a short audio clip in `voces/`, **Qwen3-TTS 0.6B** (`.venv-qwen`) clones that voice locally on GPU. Switching back to **TTS** frees GPU VRAM automatically.
4. The mixer routes both TTS and your physical mic (with an independent **Mute mic** button and live level meter) to **CABLE Input** (VB-Cable) and out through **CABLE Output** for Discord or games.

> [!NOTE]
> **How Qwen3-TTS voice cloning works:**  
> Drop any clean **3–15 s** `.wav` or `.mp3` clip into `voces/`. Optionally, click **Add clip text** in the **Qwen3** tab to save what the clip says (`.txt`), enabling **ICL mode** for much more accurate accent and intonation on longer sentences (ultra-short phrases like *"wait"* automatically stay on audio-only mode to prevent hallucinations).

---

## Requirements & Disk Space

VozChat separates the base app from optional GPU voice cloning (**Qwen3-TTS**) so it stays lightweight if you only need standard TTS + mic mixing:

### Using `VozChat.exe` (End Users — no Python installation required)
| Component | Requirement | Disk Space |
|---|---|---|
| **Operating System** | Windows 10 / 11 (64-bit) | — |
| **VozChat base (`VozChat.exe`)** | Portable (Edge TTS + Piper + Mixer + WebView) | **~48 MB** |
| **Virtual Audio ([VB-Cable](https://vb-audio.com/Cable/))** | Requires administrator & reboot on install | **~10 MB** |
| **Local audio cache (`cache/`)** | Optional, speeds up repeated phrases | **~50–100 MB** |
| **Minimum total (without Qwen3)** | — | **~150 MB free** |

### Optional: Zero-Shot Voice Cloning with Qwen3-TTS 0.6B
| Component | Requirement | Disk Space |
|---|---|---|
| **Qwen3 environment (`.venv-qwen`)** | Python 3.11 + NVIDIA GPU (CUDA) + **Status** tab installer (`instalar_qwen.bat`) | **~4–5 GB** |
| **Qwen3-TTS-12Hz-0.6B-Base weights** | Downloaded once automatically into Hugging Face cache | **~2.5 GB** |
| **Reference clips in `voces/`** | Short `.wav` / `.mp3` clips (3–15 s) + optional `.txt` | **< 5 MB each** |
| **Recommended total (with Qwen3)** | — | **~7.5–8 GB free** |

### Running from Source (Developers)
- **Python:** 3.11+ and Git
- **Dependencies:** `pip install -r requirements.txt` (~150 MB extra in `.venv`)

---

## Key Features & Shortcuts

- **Instant speech:** `Enter` speaks the message; `Shift+Enter` inserts a new line.
- **Global hotkey:** `Ctrl+Shift+Space` focuses VozChat from any game/app, and **Pin (Fijar)** keeps it always on top.
- **Native spellchecker:** offline Spanish suggestion bar (`Windows ISpellChecker`) with one-click fixes or **Fix all**.
- **Quick phrases & history:** editable quick-phrase chips and clickable history that replays the phrase and loads it back into the input box for editing.
- **Everyday accessibility & AAC:** Use the lightweight base app (~48 MB, no GPU required) as a free speech aid for mute users, aphonia, or speech difficulties — both in calls (`VB-Cable`) and in person through your PC speakers (**Monitor**).
- **Live Mic + TTS Mixer:** Speak on your real mic and type in the same channel (`CABLE Input`), with an independent **Mute mic** toggle and live VU meter.

---

## Roadmap

- **Iteration 0 (Foundation):** Repo setup, MIT license, security (`gitleaks`, `pip-audit`, Dependabot), CI, and agent skills. ✅
- **v0.1 — Proof of Concept:** Text → Edge TTS → `CABLE Input`. ✅
- **v0.2 — MVP + Status Panel:** Desktop window (`pywebview`), voice/speed/volume controls, history, local monitor, and VB-Cable diagnostics. ✅
- **v0.3 — Comfort:** Quick phrases, FIFO queue, audio cache, global hotkey, always-on-top, Piper offline fallback, and dark UI. ✅
- **v0.4 — Custom Voices:** Optional local RVC integration (later replaced by Qwen3-TTS in v1.0). ✅
- **v0.5 — Easy Setup:** Portable `VozChat.exe`, optional GPU installer, native spellchecker, and [`docs/INSTALACION.md`](docs/INSTALACION.md). ✅
- **v1.0 — Live Mic Mixer + Qwen3-TTS (`v1.0.0`):** Real mic + TTS mixer, mute-mic toggle, VU meter, 3-tab UI (`TTS` | `Qwen3` | `Estado`), and Qwen3-TTS 0.6B cloning with ICL mode. ✅
- **v1.x — Future Improvements:** Qwen3-TTS acceleration (`faster-qwen3-tts` CUDA Graphs + streaming), Discord bot mode, more languages, and LAN mobile control.

---

## Security

- The local FastAPI server listens exclusively on `127.0.0.1` and protects endpoints with a per-session random token (`X-VozChat-Token`).
- See [`SECURITY.md`](SECURITY.md) for vulnerability reporting guidelines.

---

## License

Distributed under the **MIT** License. See [`LICENSE`](LICENSE) for details.
