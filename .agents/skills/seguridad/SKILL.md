---
name: seguridad
description: Auditoría de seguridad de VozChat: secretos, gitleaks, pip-audit, validación de entradas, exposición local 127.0.0.1 y revisión de skills externas.
---

# Skill: Seguridad — VozChat

## Controles obligatorios

1. **Sin secretos en Git:** Verificar `.gitignore`, `.env.example` (sin valores reales) y ejecutar `gitleaks` antes de abrir cualquier PR.
2. **Dependencias:** Revisar `pip-audit` y alertas de Dependabot; no fijar paquetes con vulnerabilidades conocidas.
3. **Superficie local:**
   - FastAPI debe enlazar exclusivamente a `127.0.0.1`.
   - Toda petición mutadora o de audio debe validar el token aleatorio de sesión.
   - Sin CORS abierto (`*`) ni ejecución de comandos con entradas del usuario.
4. **Skills externas y terceros:** Antes de instalar o actualizar una skill externa, leer su `SKILL.md` y cualquier script asociado para descartar instrucciones maliciosas o exfiltración.
5. **Auditoría previa a cada PR:** Revisar el diff completo buscando fugas de rutas locales sensibles, credenciales, inyecciones o permisos excesivos.
