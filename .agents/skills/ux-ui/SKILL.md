---
name: ux-ui
description: Diseño e implementación de la interfaz web local de VozChat (HTML/CSS/JS en pywebview), Panel de estado, accesibilidad y verificación visual con el subagente browser.
---

# Skill: UX/UI — VozChat

## Responsabilidades

- Interfaz web local (`vozchat/web/`: `index.html`, `app.js`, `styles.css`) servida desde FastAPI en `127.0.0.1` dentro de una ventana propia con `pywebview`.
- **Ventana principal de escritura:**
  - Caja de texto con **Enter para hablar**.
  - Selector de voz, velocidad y volumen.
  - Historial con clic para repetir, botón **Detener** y cola de mensajes.
  - Frases rápidas editables (v0.3), tema oscuro y modo siempre visible.
- **Panel de estado (diagnóstico):**
  - Semáforo verde / amarillo / rojo para VB-Cable, salida de audio, motor TTS y botón **Probar** con medidor de nivel.
  - Recordatorio visual claro para elegir **CABLE Output** como micrófono en Discord.

## Verificación visual

- Siempre que haya cambios en `vozchat/web/`, verificar el renderizado, contraste, responsividad y flujos interactivos levantando el servidor local y usando el subagente `browser`.
- Cuidar accesibilidad básica: navegación por teclado, foco visible, etiquetas `aria-*` y mensajes de error comprensibles.
