# Evaluación Técnica de RVC (Voces Personalizadas) — VozChat v0.4

> **Decisión:** Integrar RVC como **módulo opcional desacoplado** (`vozchat/tts/rvc.py`) sobre la salida de Edge TTS / Piper, sin incluir modelos de voz ni exigir PyTorch (~2.5 GB) en la instalación base de VozChat.

---

## 1. Cómo funciona RVC en VozChat

```mermaid
flowchart LR
    T["Texto"] --> BASE["Voz base: Edge TTS o Piper"]
    BASE --> RVC["Conversor RVC opcional (modelo .pth + .index)"]
    RVC --> OUT["CABLE Input (VB-Cable) + Escucharme"]
```

1. VozChat genera primero el audio hablado limpio con **Edge TTS** (o **Piper** offline).
2. Si el usuario activó una voz personalizada en `voces/`, el módulo `vozchat/tts/rvc.py` convierte el timbre usando el modelo `.pth` (y su `.index` opcional) y el ajuste de tono en semitonos (`-12` a `+12`).
3. El resultado se guarda en la **caché local** (`cache/`) para que repetir frases o usar frases rápidas sea instantáneo.

---

## 2. Requisitos y rendimiento esperado

| Entorno | Requisitos | Tiempo estimado por frase (3–4 s) | Recomendación |
|---|---|---|---|
| **GPU NVIDIA (CUDA)** | `torch` (CUDA) + `rvc-python` | ~0.3 – 0.8 s | ✅ Ideal para chat en tiempo real |
| **Solo CPU** | `torch` (CPU) + `rvc-python` | ~2.5 – 6.0 s | ⚠️ Útil con frases rápidas en caché |
| **Sin RVC instalado** | Instalación base de VozChat | 0 s extra | ✅ Usa Edge TTS / Piper sin cambios |

---

## 3. Por qué es opcional

- **Tamaño:** PyTorch + CUDA + modelos base de RVC superan los **2–3 GB**, lo que rompería la portabilidad del `.exe` previsto en `v0.5` para quienes solo quieren voces genéricas.
- **Seguridad y licencias:** El repositorio permanece limpio y sin pesos binarios (`*.pth`, `*.index` bloqueados en `.gitignore`).
- **Panel de estado:** Muestra `🟡 RVC no instalado (opcional)` cuando no está presente, sin bloquear el uso normal de VozChat.

---

## 4. Política de uso responsable

1. El repositorio `JCarvajalLab/VozChat` **no distribuye ni aloja** modelos de voces de personas reales.
2. El usuario es el único responsable de los modelos `.pth` / `.index` que coloque localmente en `voces/`.
3. Está prohibido utilizar VozChat para suplantar la identidad de personas sin su consentimiento explícito, cometer fraudes o acosar a otros usuarios.
