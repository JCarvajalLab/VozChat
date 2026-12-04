# Guía de Agentes — VozChat

> [!IMPORTANT]
> **REGLA OBLIGATORIA — MEMORIA VIVA (`docs/HISTORIAL.md`):**
> 1. **Al inicio de cada chat, tarea o mejora**, debes leer [`docs/HISTORIAL.md`](docs/HISTORIAL.md) antes de hacer cambios o explorar el repositorio completo.
> 2. **Durante y al cierre de cada tarea/iteración**, debes actualizar `docs/HISTORIAL.md` con: qué se realizó, decisiones tomadas, arquitectura vigente y qué sigue por hacer.

---

## 1. Visión del proyecto y stack

- **Proyecto:** VozChat — aplicación local open source (licencia MIT) para escribir texto y reproducirlo por el micrófono virtual **VB-Cable** (`CABLE Input` → `CABLE Output`).
- **Plan completo:** [`docs/PLAN.md`](docs/PLAN.md).
- **Stack:**
  - Python 3.11
  - Backend e interfaz: FastAPI (solo `127.0.0.1`) + HTML/CSS/JS en ventana propia (`pywebview`)
  - TTS: `edge-tts` (online), `Piper` (offline en v0.3), RVC opcional (evaluación en v0.4)
  - Audio: `sounddevice` (PortAudio) + `numpy`
  - Calidad y seguridad: `pytest`, `httpx`, `gitleaks`, `pip-audit`, `Dependabot`

---

## 2. Flujo Git obligatorio

- **Ramas:**
  - `main`: producción (protegida).
  - `develop`: integración y pruebas (protegida).
  - Trabajo diario en `feature/*`, `fix/*` o `docs/*` saliendo desde `develop`.
- **Merge policy:** Solo **merge commit** (sin squash ni rebase) para conservar todos los commits atómicos hasta `main`.
- **Regla de oro:** Nunca hacer push directo ni mergear a `main`. Antigravity trabaja en ramas, verifica, audita, hace push y abre el PR; **Deo revisa y mergea**.
- **Commits:** Atómicos (1 commit = 1 cambio lógico que funciona por sí solo) y semánticos en español:
  - `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`, `security:`

---

## 3. Reglas de seguridad y calidad

- El servidor local debe escuchar **únicamente en `127.0.0.1`** y proteger sus endpoints con token aleatorio por sesión.
- Validar siempre el texto de entrada (longitud máxima, límite de mensajes por segundo) y **nunca** ejecutar comandos de sistema con texto del usuario.
- No subir secretos, `.env`, claves (`*.key`, `*.pem`) ni modelos de voz (`*.pth`, `*.index`, `*.onnx`) al repositorio.
- Revisar el contenido (`SKILL.md` y scripts) de cualquier skill externa antes de instalarla.
- Antes de cerrar cada iteración o abrir un PR hacia `main`/`develop`:
  1. Ejecutar auditoría de seguridad (`gitleaks`, `pip-audit` y revisión de código en contexto limpio).
  2. Ejecutar QA (`pytest` y checklist manual cuando aplique).
  3. Actualizar `docs/HISTORIAL.md`, `CHANGELOG.md` y documentación afectada.

---

## 4. Skills del proyecto

Las skills propias viven en `.agents/skills/<nombre>/SKILL.md`:

- `desarrollo`: Orquestación general, flujo Git, commits atómicos y memoria viva (`docs/HISTORIAL.md`).
- `backend`: FastAPI, TTS (`edge-tts`, `Piper`), `sounddevice` / VB-Cable y Panel de estado.
- `ux-ui`: Ventana `pywebview`, interfaz web local, accesibilidad y verificación visual con subagente `browser`.
- `seguridad`: Secretos, `gitleaks`, `pip-audit`, validaciones de entrada y auditoría previa a cada PR.
- `qa`: Pruebas unitarias/integración con `pytest` y checklist manual de audio por iteración.
- `docs`: `README.md`, `CHANGELOG.md`, `docs/HISTORIAL.md`, guías de instalación y metadatos del repo.
