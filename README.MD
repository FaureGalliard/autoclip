# 🎬 AutoClip

Aplicación de escritorio que convierte un video largo en **clips verticales (9:16)** listos para TikTok, Reels y YouTube Shorts — con subtítulos quemados y rótulo "Parte N", de forma totalmente automática.

Desarrollado por [fauregalliard](https://github.com/fauregalliard).

---

## ✨ Características

- **Transcripción automática** del audio con [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (modelo `small`, español).
- **Selección inteligente de clips** con **Google Gemini 2.5 Flash**: divide el video en segmentos contiguos de 60–90 s que cubren todo el contenido.
- **Render vertical 1080×1920** con `ffmpeg` (fondo negro, subtítulos incrustados y rótulo de parte).
- **Interfaz gráfica** en PyQt6 con barra de progreso en vivo.

---

## 🧩 Arquitectura

| Archivo | Responsabilidad |
|---|---|
| `main.py` | Interfaz gráfica (PyQt6) y orquestación en un hilo aparte (`QThread`). |
| `ai_engine.py` | Transcripción (Whisper) y selección de clips (Gemini). |
| `video_processor.py` | Recorte, escalado vertical, subtítulos y render con ffmpeg. |

**Flujo:** Video → Whisper (transcripción + `.srt`) → Gemini (JSON de clips) → ffmpeg (render) → `clips_generados/`.

---

## 🚀 Instalación

> Requiere **Python 3.10+** en Windows.

```bash
# 1. Clonar el repositorio
git clone https://github.com/fauregalliard/autoclip.git
cd autoclip

# 2. Crear y activar un entorno virtual
python -m venv .venv
.venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt
```

---

## 🔑 Configuración de la API Key

AutoClip usa la API de Google Gemini. Necesitas una API key gratuita desde
[Google AI Studio](https://aistudio.google.com/app/apikey).

1. Copia el archivo de ejemplo:

   ```bash
   copy .env.example .env
   ```

2. Edita `.env` y coloca tu clave:

   ```env
   GEMINI_API_KEY=tu_api_key_aqui
   ```

> ⚠️ El archivo `.env` está en `.gitignore` y **no debe subirse** al repositorio.

---

## ▶️ Uso

```bash
python main.py
```

1. Pulsa **Explorar** y selecciona un video (`.mp4`, `.mkv`, `.avi`).
2. Pulsa **GENERAR CLIPS**.
3. Espera a que termine la transcripción, el análisis y el render.
4. Los clips finales aparecen en la carpeta **`clips_generados/`**.

---

## 📦 Generar ejecutable (opcional)

```bash
pyinstaller AutoClip.spec
```

El ejecutable quedará en `dist/`.

---

## 📁 Carpetas generadas

| Carpeta | Contenido |
|---|---|
| `models/` | Modelos de Whisper descargados (se crean al primer uso). |
| `temp/` | Archivos temporales (transcripción, subtítulos, video intermedio). |
| `clips_generados/` | **Clips finales listos para publicar.** |

---

## 🛠️ Tecnologías

PyQt6 · faster-whisper · google-genai (Gemini) · moviepy · ffmpeg (imageio-ffmpeg)
