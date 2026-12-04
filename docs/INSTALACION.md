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

## 2. Abrir VozChat

### Opción A — Ejecutable portable (`VozChat.exe`)
1. Coloca `VozChat.exe` dentro de una carpeta propia (por ejemplo `C:\VozChat\`).
2. Haz doble clic en **`VozChat.exe`** (o en **`iniciar.bat`**).
3. Al abrirse, entra a la pestaña **Estado** en la barra superior para confirmar que todo esté en verde:
   - **VB-Cable instalado:** detectado `CABLE Input`.
   - **Salida configurada:** saliendo por `CABLE Input`.
   - **Motor de voz:** Edge TTS respondiendo.
4. Pulsa **Probar sonido** y verifica que la barra **Nivel de prueba** se mueva.

### Opción B — Desde código fuente (desarrolladores)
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
> Para volver a hablar con tu micrófono físico en Discord, simplemente cambia el **Dispositivo de entrada** de vuelta a tu micrófono normal.

---

## 4. Agregar voces y soporte RVC opcional

Todo lo que agregues se guarda **dentro de la misma carpeta** donde está `VozChat.exe`:

| Carpeta / Archivo | Qué contiene | Cómo eliminar |
|---|---|---|
| `voces/` | Tus modelos `.pth`, `.index` (RVC) o `.onnx` (Piper offline) | Borra el archivo o la carpeta |
| `cache/` | Frases rápidas y audio en caché | Borra la carpeta `cache/` |
| `.venv-rvc/` | Entorno opcional de RVC (~4.5 GB si decides instalarlo) | Borra la carpeta `.venv-rvc/` |

- **Para agregar una voz:** pulsa **`+ Agregar`** junto a *Voz personalizada (RVC)* y selecciona tus archivos `.pth` / `.index` / `.onnx`.
- **Para activar la conversión RVC (opcional, recomendado GPU NVIDIA):** ejecuta **`instalar_rvc.bat`** dentro de la carpeta de VozChat. Si alguna vez quieres quitar RVC, basta con borrar la carpeta `.venv-rvc/`.
