Vamos a desarrollar **VozChat**, un aplicativo local open source (licencia MIT) en Python + FastAPI + web local para escribir texto y enviarlo al micrófono virtual VB-Cable.

Antes de hacer cambios, lee `docs/HISTORIAL.md` (memoria viva del proyecto) y `docs/PLAN.md` dentro de esta carpeta (`C:\Users\railg\Desktop\TTS`), y comienza directamente con la **Iteración 0 (Cimientos)**:

1. Inicializa Git aquí y crea el repositorio público `JCarvajalLab/VozChat` con `gh` (licencia MIT).
2. Crea los archivos base: `LICENSE`, `.gitignore`, `.env.example`, `.gitleaks.toml`, `.pre-commit-config.yaml`, `SECURITY.md`, `README.md`, `CHANGELOG.md`, `AGENTS.md` y mantén `docs/HISTORIAL.md` como memoria viva del proyecto.
3. Crea las 6 skills propias en `.agents/skills/` (`desarrollo`, `backend`, `ux-ui`, `seguridad`, `qa`, `docs`), revisa las 3 skills externas recomendadas (`fastapi/fastapi@fastapi`, `wshobson/agents@python-testing-patterns`, `anthropics/skills@frontend-design`) antes de instalarlas con `npx skills add` y configúralas en el repo.
4. Configura `.github/` (CI con pytest, gitleaks y pip-audit; Dependabot; plantillas de issues y PR).
5. Crea las ramas `main` y `develop`, configura en GitHub el merge solo con **merge commit** (sin squash ni rebase) y protege `main` y `develop`.

Reglas de trabajo obligatorias:
- **Memoria viva (`docs/HISTORIAL.md`):** En `AGENTS.md` y en la skill `desarrollo`, deja como regla obligatoria leer `docs/HISTORIAL.md` al inicio de cada chat o mejora, y actualizarlo constantemente con lo realizado, decisiones tomadas, arquitectura vigente y lo próximo por hacer (para no tener que leer todo el proyecto en futuros chats).
- Commits atómicos y semánticos en español (`feat:`, `chore:`, `docs:`, `security:`, etc.).
- Nunca hagas push directo ni mergees a `main` (yo reviso y apruebo los PRs).
- Audita seguridad antes de cerrar la Iteración 0, actualiza `docs/HISTORIAL.md` con lo hecho y lo siguiente, y preséntame el resumen y el PR listo para revisar.
