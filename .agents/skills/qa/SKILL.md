---
name: qa
description: Aseguramiento de calidad de VozChat: pruebas automatizadas con pytest y httpx, mocks de audio/TTS y checklist manual de audio por iteración.
---

# Skill: QA — VozChat

## Pruebas automatizadas

- Framework: `pytest` + `httpx` (para endpoints FastAPI).
- Aislar dispositivos de audio reales (`sounddevice`) y llamadas de red (`edge-tts`) mediante mocks o dobles de prueba en CI para que los tests corran sin hardware de audio ni internet.
- Cubrir casos límite: texto vacío, texto mayor al máximo permitido, rate limiting, token de sesión inválido y ausencia de VB-Cable.

## Checklist manual por iteración

- En Windows con **VB-Cable** instalado:
  1. Verificar que el Panel de estado detecta `CABLE Input`.
  2. Ejecutar el botón **Probar** y confirmar salida de audio.
  3. Probar en Discord / llamada real con `CABLE Output` seleccionado como micrófono.
- Nunca reportar una iteración como lista sin correr `pytest` después del último cambio.
