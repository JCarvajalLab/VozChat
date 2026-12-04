---
name: backend
description: Desarrollo del backend de VozChat en Python 3.11 + FastAPI (127.0.0.1), motores TTS (edge-tts, Piper, RVC en v0.4), audio con sounddevice/numpy, VB-Cable y Panel de estado.
---

# Skill: Backend — VozChat

## Responsabilidades

- Servidor **FastAPI** escuchando exclusivamente en `127.0.0.1` con autenticación por token aleatorio generado por sesión.
- **Detección y reproducción de audio (`vozchat/audio/`):**
  - Detectar dispositivos con `sounddevice` (PortAudio) y `numpy`.
  - Localizar automáticamente **CABLE Input** (VB-Cable) como salida principal y permitir salida opcional a audífonos ("escucharme").
- **Motores TTS (`vozchat/tts/`):**
  - `edge.py`: `edge-tts` (voces neuronales en español, sin API key).
  - `piper.py`: Piper offline como respaldo (v0.3).
  - `rvc.py`: evaluación opcional de voces personalizadas en v0.4 usando `voces/`.
- **Panel de estado (`vozchat/diagnostico.py`):**
  - Verificar VB-Cable instalado, salida configurada, motor de voz disponible, audífonos opcionales y prueba rápida de sonido.

## Reglas técnicas

- Validar siempre la longitud máxima del texto y aplicar límite de mensajes por segundo.
- Nunca pasar texto del usuario a `subprocess`, `os.system`, `eval` o similares.
- Manejar desconexiones o ausencia de VB-Cable con mensajes claros y accionables para el Panel de estado.
