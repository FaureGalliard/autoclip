# 🎬 AutoClip

Desktop app that turns a long video into **vertical clips (9:16)** ready for TikTok, Reels and YouTube Shorts — with burned-in subtitles and a "Part N" label, fully automatically.

Built by [fauregalliard](https://github.com/fauregalliard).

---

## ✨ Features

- **Automatic transcription** of the audio with [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (`small` model), with **automatic GPU acceleration** (CUDA if available, otherwise CPU).
- **Smart clip selection** with **Google Gemini 2.5 Flash**: splits the video into contiguous 60–90 s segments covering the whole content.
- **Vertical 1080×1920 rendering** in a single `ffmpeg` pass (black background, burned-in subtitles and part label).
- **Graphical interface** in PySide6 with a live progress bar and a **multilingual UI** (es/en) via Qt's native translation system.

---

## 🧩 Architecture

**Hexagonal (Ports & Adapters)** architecture. Dependencies always point toward the
core: `ui → application → domain`, and adapters implement the *ports* defined by the
domain. The code lives in `src/` and runs with `python main.py`.

```
├── main.py                # entry point (composition root)
└── src/
    ├── config.py          # Settings: env, paths and parameters (single source of truth)
    ├── domain/            # pure core
    │   ├── models.py      # Clip, Segment, Transcription
    │   └── ports.py       # contracts: Transcriber, ClipSelector, Renderer, ProgressReporter
    ├── application/
    │   └── generate_clips.py  # use case that orchestrates the ports
    ├── adapters/          # concrete implementations
    │   ├── transcription/ # Whisper (GPU/CPU auto)
    │   ├── selection/     # Gemini (+ prompts)
    │   └── rendering/     # single-pass ffmpeg (+ subtitles)
    └── ui/                # input adapter (PySide6)
        └── i18n/          # translations: .ts (source) and .qm (compiled)
```

**Flow:** Video → Whisper (transcription) → Gemini (clip JSON) → ffmpeg (render) → `clips_generados/`.

---

## 🚀 Installation

> Requires **Python 3.10+** on Windows.

```bash
# 1. Clone the repository
git clone https://github.com/fauregalliard/autoclip.git
cd autoclip

# 2. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

---

## 🔑 API Key setup

AutoClip uses the Google Gemini API. You need a free API key from
[Google AI Studio](https://aistudio.google.com/app/apikey).

Create a `.env` file in the project root with your key:

```env
GEMINI_API_KEY=your_api_key_here
```

> Optional: `WHISPER_DEVICE` and `WHISPER_COMPUTE_TYPE` to force GPU/CPU (default `auto`).

> ⚠️ The `.env` file is in `.gitignore` and **must not be committed**.

---

## ▶️ Usage

```bash
python main.py
```

1. **Drag a video** onto the drop zone, or **click it** to choose one (`.mp4`, `.mkv`, `.avi`).
2. Click **GENERATE CLIPS**.
3. Wait for transcription, analysis and rendering to finish.
4. The final clips appear in the **`clips_generados/`** folder.

---

## 📦 Build an executable (optional)

```bash
pyinstaller AutoClip.spec
```

The executable is generated in `dist/`.

---

## 🌐 Translations (i18n)

The UI uses Qt's native system (`tr()` + `QTranslator`). The source language is
Spanish; English lives in `src/ui/i18n/app_en.ts` (editable) compiled to `.qm`.

To regenerate after changing UI texts:

```bash
# 1. Extract new texts from the code into the .ts
pyside6-lupdate src/ui/app.py src/ui/drop_zone.py -ts src/ui/i18n/app_en.ts
# 2. Translate the .ts (by hand or with Qt Linguist) and compile to .qm
pyside6-lrelease src/ui/i18n/app_en.ts -qm src/ui/i18n/app_en.qm
```

---

## 📁 Generated folders

| Folder | Contents |
|---|---|
| `models/` | Downloaded Whisper models (created on first run). |
| `temp/` | Temporary files (transcription, subtitles). |
| `clips_generados/` | **Final clips ready to publish.** |

---

## 🛠️ Tech stack

PySide6 · faster-whisper · google-genai (Gemini) · ffmpeg (imageio-ffmpeg)

---

## 📄 License

Copyright (C) 2026 fauregalliard.

This program is free software: you can redistribute it and/or modify it under
the terms of the **GNU General Public License v3.0** as published by the Free
Software Foundation. It is distributed WITHOUT ANY WARRANTY. See [LICENSE](LICENSE)
for the full text.

> Copyleft: any modified version you distribute must also be released under the
> GPL-3.0, keeping the source open.
