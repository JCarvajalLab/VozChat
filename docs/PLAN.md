# Plan final: VozChat, escribe y que suene por el micrófono

> **Versión del plan:** v4 (final, aprobado para iniciar)
> **Costo:** $0 · **Licencia:** MIT · **Repo:** `JCarvajalLab/VozChat` (público)
> **Idea:** Escribo *"Hola chicos, no puedo hablar pero puedo escribir"*, presiono Enter y todos en el chat de voz lo escuchan, como si saliera de un micrófono.
> **Ejecución:** en un chat nuevo de Antigravity (ver sección 11).

---

## 1. Decisiones tomadas

| Tema | Decisión |
|---|---|
| Nombre | **VozChat** |
| Audio | VozChat reproduce la voz **solo en el micrófono virtual VB-Cable** ("CABLE Input"). En Discord se elige **CABLE Output** como micrófono |
| Micrófono real | **No se usa ni se mezcla** en v0.x. VozChat no toca tu micrófono principal. *Mezclar voz real + texto a la vez* queda como **primera mejora de v1.x** |
| Menú en la bandeja | ❌ Descartado: no hace falta, porque no se controla el micrófono real |
| Iniciar con Windows | ❌ Descartado. Se reemplaza por un **Panel de estado** (verde/rojo) que revisa que todo funcione |
| VoiceMeeter | ❌ No se usa |
| Voces | Genéricas incluidas (Edge TTS / Piper). Las personalizadas (RVC) se evalúan en v0.4 y solo como "agrega las tuyas" (el repo no trae voces de personas reales) |
| Modo directo sin VB-Cable (APO) | Experimento futuro v1.x, desactivado por defecto |
| Skills externas | Se instalan las 3 recomendadas |
| Certificados | No se necesitan. Firma opcional del `.exe` con **SignPath.io** (gratis para open source) |

---

## 2. Cómo funciona

```mermaid
flowchart LR
    T["Texto escrito en VozChat"] --> TTS["Voz genérica: Edge TTS / Piper"]
    TTS --> V["VozChat (reproductor)"]
    V -->|"salida principal"| CI["CABLE Input (VB-Cable)"]
    V -.->|"opcional: escucharme"| AUD["Mis audífonos"]
    CI --> CO["CABLE Output"]
    CO --> D["Discord / juego / Meet: micrófono = CABLE Output"]
```

**Uso típico:** cuando no puedo hablar, en Discord cambio el micrófono a **CABLE Output** y escribo en VozChat. Cuando quiero volver a hablar, vuelvo a poner mi micrófono normal en Discord. La guía lo explica con capturas.

---

## 3. Panel de estado (diagnóstico)

Una sección visible en la ventana (y que se abre sola la primera vez) que revisa todo y muestra cada punto en **verde / amarillo / rojo** con la solución al lado:

| Revisión | 🟢 OK | 🔴 / 🟡 Problema → qué muestra |
|---|---|---|
| **VB-Cable instalado** | "CABLE Input" detectado | 🔴 "No tienes VB-Cable" → botón **Descargar** (sitio oficial) + aviso "reinicia después de instalar" |
| **Salida configurada** | CABLE Input seleccionado como salida | 🟡 "La voz está saliendo por otro dispositivo" → botón **Usar CABLE Input** |
| **Motor de voz** | Edge TTS responde | 🟡 "Sin internet: usando voz offline (Piper)" · 🔴 si no hay ningún motor |
| **Escucharme (opcional)** | Audífonos seleccionados | ⚪ "Desactivado" (informativo) |
| **Prueba de sonido** | Botón **Probar**: dice *"Hola, esto es VozChat"* por el cable y muestra un medidor de nivel | 🔴 si el audio no se pudo reproducir |
| **Recordatorio Discord** | — | ℹ️ "En Discord, elige *CABLE Output* como micrófono" + imagen guía |
| *(v0.4)* **Voces personalizadas** | GPU/RVC disponibles | 🟡 "RVC no instalado (opcional)" |

- Se puede **re-ejecutar** cuando quieras con un botón ("Revisar de nuevo").
- Si algo está en rojo, la ventana principal muestra un **aviso arriba** hasta que se arregle.

---

## 4. Ventana para escribir

- Caja de texto + **Enter para hablar**.
- Selector de voz, velocidad y volumen.
- **Historial** (clic para repetir), botón **Detener** y **cola** si escribes varios mensajes seguidos.
- **Frases rápidas** (botones editables: "jaja", "espera", "gg", "no puedo hablar").
- Opción **siempre visible** (encima del juego) y **atajo global** para enfocar la caja de texto (por ejemplo `Ctrl+Shift+Espacio`).
- Indicador pequeño del Panel de estado (verde/rojo) en la esquina.

---

## 5. Stack (todo gratis)

| Capa | Tecnología |
|---|---|
| App | Python 3.11 |
| Voz online | **edge-tts**: voces neuronales en español, sin API key |
| Voz offline (respaldo) | **Piper** |
| Audio (dispositivos y reproducción) | **sounddevice** (PortAudio) + numpy |
| Interfaz | **FastAPI** (solo en `127.0.0.1`) + HTML/CSS/JS, en ventana propia con **pywebview** |
| Atajo global | `pynput` / `keyboard` |
| Voces personalizadas (v0.4) | **RVC** (GPU, opcional) |
| Calidad / seguridad | pytest, httpx, gitleaks, pip-audit, Dependabot |
| Empaquetado (v0.5) | PyInstaller + SignPath (opcional) |

---

## 6. Iteraciones

Cada iteración cierra así: **auditoría de seguridad → QA → docs → PR `develop` → `main` → tag `v0.x.0` → retrospectiva** ("¿qué mejoramos?", queda en `docs/HISTORIAL.md`).

```mermaid
flowchart TD
    I0["Iteración 0: Cimientos"] --> I1["v0.1: Prueba de concepto"]
    I1 --> I2["v0.2: MVP + Panel de estado"]
    I2 --> I3["v0.3: Comodidad"]
    I3 --> I4["v0.4: Voces personalizadas (evaluación)"]
    I4 --> I5["v0.5: Instalación fácil"]
    I5 --> I6["v1.x: Mejoras + experimentos"]
```

| Iteración | Contenido | Criterio de "listo" |
|---|---|---|
| **0. Cimientos** | Crear repo, MIT, `.gitignore`, `.env.example`, `AGENTS.md`, 6 skills propias + 3 externas, `docs/PLAN.md` y **`docs/HISTORIAL.md` (memoria viva)**, gitleaks (pre-commit + CI), ramas `main`/`develop`, protección de ramas, solo merge commit | CI en verde y repo configurado |
| **v0.1 Prueba de concepto** | Script: texto → Edge TTS → CABLE Input | **Un amigo escucha la frase en Discord** ✅ |
| **v0.2 MVP** | Ventana para escribir, voces, velocidad y volumen, historial, Detener, "escucharme" y **Panel de estado** con detección de VB-Cable | Usado en una partida real |
| **v0.3 Comodidad** | Frases rápidas, cola, caché, atajo global, siempre visible, Piper offline, tema oscuro | Sin fricción durante el juego |
| **v0.4 Voces personalizadas** | Evaluar RVC con la carpeta `voces/` (vacía en el repo) y una política de uso responsable | Decisión documentada + prueba |
| **v0.5 Instalación fácil** | `.exe` (PyInstaller), guía con capturas, firma opcional con SignPath | Un amigo lo instala solo |
| **v1.x Mejoras** | Issues, en orden de prioridad: **1) Voz real + texto a la vez** (VozChat mezcla tu micrófono real con la voz leída hacia el cable, con un botón para silenciar tu micrófono; así no hay que cambiar el micrófono en Discord para volver a hablar) · 2) bot de Discord · 3) más idiomas · 4) modo celular en red local · 5) **experimento modo directo (APO)** | Según votación/prueba |

> [!WARNING]
> **Modo directo (APO):** evitaría cambiar el micrófono en Discord, pero apaga una protección de audio de Windows, puede dejar el micrófono sin funcionar, se rompe con actualizaciones y podría chocar con anti-cheats (Vanguard). Solo se haría en una rama experimental.

---

## 7. Flujo Git

```mermaid
flowchart LR
    F["feature/* · fix/* · docs/*"] -->|"PR + merge commit"| D["develop (pruebas)"]
    D -->|"PR al cerrar iteración + merge commit + tag"| M["main (producción)"]
```

- **Commits atómicos:** 1 commit = 1 cambio lógico que funciona por sí solo.
- **Semánticos en español:** `feat:`, `fix:`, `docs:`, `test:`, `refactor:`, `chore:`, `security:`.
- **Sin squash ni rebase:** en GitHub solo queda habilitado *"Create a merge commit"*, así **todos los commits llegan a `main`**.
- **Ramas protegidas:** `main` y `develop` solo aceptan PR con CI en verde.
- **Regla de oro:** Antigravity trabaja en ramas, prueba, audita, hace push y abre el PR. **Deo revisa y mergea.**
- **Versiones:** tags `vX.Y.Z` + `CHANGELOG.md`.
- **Memoria viva (`docs/HISTORIAL.md`):** archivo resumen pensado para que cualquier agente o chat nuevo entienda el estado del proyecto sin leer todo el código. Se actualiza de forma obligatoria en cada cambio importante o cierre de tarea/iteración con:
  - **Qué está hecho** (funcionalidades listas, archivos clave, arquitectura vigente y decisiones tomadas).
  - **Qué está en curso / próximo a realizar** (siguiente paso o iteración).
  - **Cambios recientes y retrospectiva** (qué se cambió, por qué y qué mejorar).
  - Regla en `AGENTS.md`: al iniciar un chat o pedir una mejora, **leer `docs/HISTORIAL.md` primero**.

---

## 8. Seguridad

- `.gitignore` desde el primer commit: `.env`, `*.key`, `*.pem`, `secrets/`, `venv/`, `__pycache__/`, `cache/`, `audio_generado/`, `voces/*` (excepto `README.md`), `*.pth`, `*.index`, `*.onnx`, `*.log`, `dist/`, `build/`.
- `.env.example` sin valores reales.
- **gitleaks** en pre-commit y en GitHub Actions.
- **Dependabot + pip-audit.**
- Servidor interno **solo en `127.0.0.1`** + token aleatorio por sesión.
- Validación: largo máximo de texto, límite de mensajes por segundo y nunca ejecutar comandos con el texto.
- `SECURITY.md` + revisión de cada skill externa (su `SKILL.md` y scripts) antes de instalarla.

---

## 9. Agentes y skills

### Propias (`.agents/skills/<nombre>/SKILL.md`)
| Skill | Rol |
|---|---|
| `desarrollo` | Orquesta, commits atómicos, ramas, convenciones |
| `backend` | TTS, reproducción de audio, detección de dispositivos y VB-Cable, Panel de estado, RVC |
| `ux-ui` | Ventana, Panel de estado, accesibilidad (revisa con el subagente `browser`) |
| `seguridad` | Secretos, dependencias, validaciones, auditoría previa a cada PR en contexto limpio |
| `qa` | pytest + checklist manual de audio por iteración |
| `docs` | README, guía con capturas, CHANGELOG, descripción y topics del repo |

### Externas (skills.sh)
| Skill | Uso | Instalaciones |
|---|---|---|
| `fastapi/fastapi@fastapi` | Backend (oficial) | 17,3K |
| `wshobson/agents@python-testing-patterns` | QA | 42,6K |
| `anthropics/skills@frontend-design` | UX/UI | 1,2M |

---

## 10. Estructura del repo y responsables

```
VozChat/
├── AGENTS.md
├── .agents/skills/          ← propias + externas
├── .github/  (workflows/ci.yml, dependabot.yml, ISSUE_TEMPLATE/, pull_request_template.md)
├── vozchat/
│   ├── __main__.py          ← arranque (servidor + ventana)
│   ├── audio/               ← dispositivos.py, reproductor.py
│   ├── tts/                 ← edge.py, piper.py, (rvc.py en v0.4)
│   ├── diagnostico.py       ← Panel de estado
│   ├── atajos.py · config.py
│   └── web/                 ← index.html, app.js, styles.css
├── voces/README.md
├── tests/
├── docs/  (PLAN.md, HISTORIAL.md, INSTALACION.md, img/)
├── .gitignore · .env.example · .gitleaks.toml · .pre-commit-config.yaml
├── LICENSE · README.md · CHANGELOG.md · SECURITY.md
└── requirements.txt · iniciar.bat
```

| Tarea | Quién |
|---|---|
| Crear el repo `JCarvajalLab/VozChat`, ramas, protección y "solo merge commit" | **Antigravity** (GitHub CLI ya tiene sesión iniciada como `JCarvajalLab`) |
| Instalar **VB-Cable** (pide administrador y reiniciar) | **Deo**: https://vb-audio.com/Cable/ |
| Código, tests, auditorías, push y PRs | **Antigravity** |
| Revisar y mergear PRs | **Deo** |
| Pruebas reales en Discord (v0.1 y v0.2) | **Deo** + amigos |

---

## 11. Cómo arrancar en el chat nuevo

1. Abre un chat nuevo en Antigravity con la carpeta `C:\Users\railg\Desktop\TTS` como espacio de trabajo.
2. Pega el prompt que está en `C:\Users\railg\Desktop\TTS\PROMPT_INICIO.md`.
