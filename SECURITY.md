# Política de Seguridad — VozChat

## Versiones soportadas

VozChat está en desarrollo activo (pre-v1.0). Las correcciones de seguridad se aplican sobre la rama `develop` y se publican en `main` mediante releases etiquetados.

## Cómo reportar una vulnerabilidad

Si encuentras un problema de seguridad, **no abras un issue público**. Repórtalo de forma privada mediante:

1. **GitHub Security Advisories** en el repositorio `JCarvajalLab/VozChat` (*Security → Advisories → Report a vulnerability*).
2. Si no puedes usar Advisories, contacta al mantenedor a través de GitHub (`@JCarvajalLab`).

Incluye pasos para reproducir el problema, impacto esperado y, si es posible, una propuesta de mitigación.

## Principios de seguridad del proyecto

- **Exposición local únicamente:** El servidor FastAPI escucha exclusivamente en `127.0.0.1` y requiere un token aleatorio generado por sesión.
- **Validación de entradas:** El texto ingresado tiene longitud máxima acotada, límite de tasa por segundo y nunca se pasa a intérpretes de comandos ni shells.
- **Sin secretos en el repositorio:** Se utiliza `gitleaks` en `pre-commit` y en GitHub Actions, además de `.gitignore` estricto para `.env`, claves y modelos.
- **Dependencias auditadas:** `Dependabot` y `pip-audit` revisan vulnerabilidades conocidas en paquetes Python y acciones de GitHub.
- **Voces personalizadas (v0.4+):** El repositorio no incluye modelos de voces de personas reales. Cualquier uso futuro de RVC es local y bajo responsabilidad del usuario.
