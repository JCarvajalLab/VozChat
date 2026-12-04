---
name: desarrollo
description: Orquestación general de VozChat: memoria viva en docs/HISTORIAL.md, flujo Git, commits atómicos semánticos en español y coordinación de iteraciones.
---

# Skill: Desarrollo — VozChat

## Regla obligatoria: Memoria viva (`docs/HISTORIAL.md`)

1. **Antes de iniciar cualquier tarea, chat o mejora**, lee `docs/HISTORIAL.md` para conocer el estado actual, arquitectura vigente y próximos pasos sin tener que leer todo el repositorio.
2. **Durante y al cierre de cada tarea o iteración**, actualiza `docs/HISTORIAL.md` con:
   - Qué se implementó o cambió y qué archivos clave se crearon/modificaron.
   - Decisiones técnicas tomadas y arquitectura vigente.
   - Qué queda pendiente o próximo por hacer.

## Flujo Git y convenciones

- **Ramas:** Trabaja siempre en `feature/*`, `fix/*` o `docs/*` creadas desde `develop`.
- **Prohibido:** Hacer push directo o mergear a `main` (Deo revisa y mergea los PRs).
- **Merge policy:** Solo **merge commit** (sin squash ni rebase).
- **Commits atómicos y semánticos en español:**
  - `feat:` nueva funcionalidad
  - `fix:` corrección de error
  - `docs:` documentación o memoria viva
  - `test:` pruebas automatizadas
  - `refactor:` refactorización sin cambio de comportamiento
  - `chore:` mantenimiento, configuración o CI
  - `security:` endurecimiento o auditoría de seguridad

## Cierre de iteración

Al cerrar cada iteración, coordina en orden:
1. Auditoría de seguridad (skill `seguridad`).
2. Pruebas y verificación QA (skill `qa`).
3. Actualización de `docs/HISTORIAL.md`, `CHANGELOG.md` y documentación (skill `docs`).
4. Push de la rama y apertura de PR hacia `develop` (o de `develop` hacia `main` al liberar versión).
