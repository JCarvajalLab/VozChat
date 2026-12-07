# Carpeta `voces/`

Esta carpeta está reservada para clips de voz de referencia locales (**Qwen3-TTS** Zero-Shot) o modelos **Piper** (`.onnx`) offline.

## Cómo agregar una voz clonada (Qwen3-TTS)

1. Coloca un clip de audio limpio de **3–15 segundos** (`.wav` o `.mp3`, sin música de fondo ni eco) directamente aquí o dentro de una subcarpeta:
   - `voces/mi_voz.wav` (o `.mp3`)
   - Opcional (recomendado para mejor acento en frases largas): añade el texto exacto que dice el clip desde la pestaña **Qwen3** con el botón **Agregar texto del clip** (se guarda automáticamente como `voces/mi_voz.txt`).
2. Instala el soporte opcional de Qwen3-TTS desde la pestaña **Estado** → **Instalar Qwen3** (o descargando y ejecutando `instalar_qwen.bat` junto a `VozChat.exe`).
3. Reinicia o pulsa **↻** junto al selector en la pestaña **Qwen3**.

## Reglas importantes y uso responsable

- El repositorio **no incluye** clips de voz ni modelos pesados.
- Los archivos de audio y modelos (`*.wav`, `*.mp3`, `*.pth`, `*.index`, `*.onnx`) están excluidos en `.gitignore` para no subirlos por error.
- **Uso responsable:** Usa únicamente voces propias o con consentimiento explícito, respetando las leyes locales y términos de servicio de tus plataformas de voz.
