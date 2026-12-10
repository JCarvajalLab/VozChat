# Guía de Instalación y Uso — VozChat

Esta guía explica cómo poner en marcha **VozChat** en Windows en menos de 5 minutos, sin conocimientos técnicos previos.

---

## 1. Instalar el micrófono virtual (VB-Cable)

VozChat envía tu voz generada hacia un cable virtual llamado **CABLE Input**, y tus juegos o Discord la escuchan desde **CABLE Output**.

1. Descarga **VB-Cable** gratis desde el sitio oficial: [vb-audio.com/Cable](https://vb-audio.com/Cable/).
2. Extrae el `.zip` y haz clic derecho en **`VBCABLE_Setup_x64.exe` → Ejecutar como administrador**.
3. Presiona **Install Driver** y **reinicia Windows** cuando termine.

> [!IMPORTANT]
> Si no reinicias Windows después de instalar VB-Cable, VozChat y Discord no detectarán el micrófono virtual.

---

## 2. Instalar y abrir VozChat

### Opción A — Instalador Windows (`VozChat-Setup.exe`, recomendado)
1. Descarga **`VozChat-Setup.exe`** desde [GitHub Releases](https://github.com/JCarvajalLab/VozChat/releases/latest) y ejecútalo.
2. El asistente instalará VozChat en `C:\VozChat\` (puedes cambiar la carpeta si prefieres) y creará acceso directo en el Escritorio.
3. Si tienes GPU NVIDIA y quieres clonación de voz, puedes marcar la casilla opcional de **Qwen3-TTS** al instalar (o hacerlo después desde la app).
4. Cuando salga una versión nueva, basta con ejecutar el nuevo `VozChat-Setup.exe`: detectará tu instalación previa, actualizará en **2 clics** conservando tus `voces/` y volverá a abrir VozChat.

### Opción B — Ejecutable portable (`VozChat.exe`)
1. Coloca `VozChat.exe` dentro de una carpeta propia (por ejemplo `C:\VozChat\`).
2. Haz doble clic en **`VozChat.exe`**.
3. Entra a la pestaña **Estado** en la barra superior para confirmar que todo esté en verde (**VB-Cable instalado**, **Salida configurada**, **Motor de voz**) y pulsa **Probar sonido**.

### Opción C — Desde código fuente (desarrolladores)
```powershell
python -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\python.exe -m vozchat
```

---

## 3. Configurar Discord (o tu juego)

1. Abre **Discord → Ajustes de usuario (⚙️) → Voz y video**.
2. En **Dispositivo de entrada**, selecciona **`CABLE Output (VB-Audio Virtual Cable)`**.
3. En **Modo de entrada**, deja *Actividad de voz* (recomendado).
4. Escribe una frase en VozChat y presiona **Enter**: tus amigos la escucharán en el canal de voz.

> [!TIP]
> También puedes activar **Mi micrófono (mezcla hacia VB-Cable)** dentro de VozChat para hablar con tu voz real y usar TTS/Qwen3 por el mismo canal sin tener que cambiar el micrófono en Discord.

---

## 4. Clonación de voz con Qwen3-TTS (opcional) y carpetas locales

Todo lo que agregues se guarda **dentro de la misma carpeta** donde está instalado VozChat:

| Carpeta | Qué contiene | Cómo eliminar |
|---|---|---|
| `voces/` | Tus clips `.wav` / `.mp3` (3–15 s) + `.txt` opcional para Qwen3, o `.onnx` (Piper offline) | Borra el archivo o la carpeta |
| `cache/` | Audios en caché y frases rápidas | Pulsa **Limpiar caché** en `⚙️ Configuración` |
| `.venv-qwen/` | Entorno aislado opcional de Qwen3-TTS (~4–5 GB) | Pulsa **Desinstalar Qwen3** en **Estado** (o usa el desinstalador de Windows) |

- **Para activar Qwen3-TTS desde la app:** entra a la pestaña **Estado** y pulsa **Instalar Qwen3** (verás la barra de progreso y podrás cancelar en cualquier momento).
- **Para agregar una voz:** guarda un clip limpio de 3–15 s en `voces/` (puedes abrir la carpeta desde el botón **Abrir** en la pestaña **Qwen3**) y pulsa el botón recargar.
