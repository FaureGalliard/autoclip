# 🎬 AutoClip

Aplicación de escritorio que convierte un video largo en **clips verticales (9:16)** listos para TikTok, Reels y YouTube Shorts — con subtítulos quemados y rótulo "Parte N", de forma totalmente automática.

Desarrollado por [fauregalliard](https://github.com/fauregalliard).

---

## ✨ Características

- **Transcripción automática** del audio con [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (modelo `small`, español), con **aceleración GPU automática** (CUDA si está disponible, si no CPU).
- **Selección inteligente de clips** con **Google Gemini 2.5 Flash**: divide el video en segmentos contiguos de 60–90 s que cubren todo el contenido.
- **Render vertical 1080×1920** en una sola pasada de `ffmpeg` (fondo negro, subtítulos incrustados y rótulo de parte).
- **Interfaz gráfica** en PyQt6 con barra de progreso en vivo.

---

## 🧩 Arquitectura

Arquitectura **hexagonal (Ports & Adapters)**. Las dependencias apuntan siempre
hacia el núcleo: `ui → application → domain`, y los adaptadores implementan los
*ports* que define el dominio. El código vive en `src/` y se ejecuta con
`python main.py`.

```
├── main.py                # punto de entrada (composition root)
└── src/
    ├── config.py          # Settings: env, rutas y parámetros (única fuente de verdad)
    ├── domain/            # núcleo puro
    │   ├── models.py      # Clip, Segment, Transcription
    │   └── ports.py       # contratos: Transcriber, ClipSelector, Renderer, ProgressReporter
    ├── application/
    │   └── generate_clips.py  # caso de uso que orquesta los ports
    ├── adapters/          # implementaciones concretas
    │   ├── transcription/ # Whisper (GPU/CPU auto)
    │   ├── selection/     # Gemini (+ prompts)
    │   └── rendering/     # ffmpeg en una pasada (+ subtítulos)
    └── ui/                # adaptador de entrada (PyQt6)
```

**Flujo:** Video → Whisper (transcripción) → Gemini (JSON de clips) → ffmpeg (render) → `clips_generados/`.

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

Crea un archivo `.env` en la raíz del proyecto con tu clave:

```env
GEMINI_API_KEY=tu_api_key_aqui
```

> Opcional: `WHISPER_DEVICE` y `WHISPER_COMPUTE_TYPE` para forzar GPU/CPU (por defecto `auto`).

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

PyQt6 · faster-whisper · google-genai (Gemini) · ffmpeg (imageio-ffmpeg)
