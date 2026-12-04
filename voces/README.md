# Carpeta `voces/`

Esta carpeta está reservada para modelos de voz personalizados locales (**RVC** en `v0.4+` o modelos **Piper** `.onnx` offline).

## Cómo agregar una voz personalizada (RVC)

1. Coloca tu archivo `.pth` (y opcionalmente su `.index` con el mismo nombre base) directamente aquí o dentro de una subcarpeta:
   - `voces/mi_voz.pth` + `voces/mi_voz.index`
   - o `voces/mi_voz/mi_voz.pth` + `voces/mi_voz/mi_voz.index`
2. Instala el soporte opcional de RVC en tu entorno virtual si deseas conversión local:
   ```powershell
   .\.venv\Scripts\pip.exe install rvc-python
   ```
   *(Recomendado contar con GPU NVIDIA CUDA para menor latencia).*
3. Reinicia o pulsa **Revisar de nuevo** en el Panel de estado de VozChat y selecciona tu voz en **Voz personalizada (RVC)**.

## Reglas importantes y uso responsable

- El repositorio **no incluye** modelos de voz ni voces de personas reales.
- Todos los archivos de modelos (`*.pth`, `*.index`, `*.onnx`) están excluidos en `.gitignore` para no subirlos por error.
- **Uso responsable:** Usa únicamente modelos propios o con consentimiento explícito, respetando las leyes locales y términos de servicio de tus plataformas de voz.
