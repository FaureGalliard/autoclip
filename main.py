"""Punto de entrada de AutoClip (app de escritorio).

Ejecutar con:  python main.py

Aquí se construyen las implementaciones concretas (adaptadores) y se "cablean"
al caso de uso. Es el único lugar que conoce todas las piezas a la vez.
"""
import os
import sys

# El código vive en src/ (estilo Next.js); lo añadimos al path de imports.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from PySide6.QtWidgets import QApplication, QMessageBox

from adapters.rendering.ffmpeg_renderer import FfmpegRenderer
from adapters.selection.gemini_selector import GeminiSelector
from adapters.transcription.whisper_transcriber import WhisperTranscriber
from application.generate_clips import GenerateClipsUseCase
from config import Settings
from ui.app import AutoClipApp


def main() -> None:
    app = QApplication(sys.argv)

    try:
        settings = Settings.from_env()
    except ValueError as e:
        QMessageBox.critical(None, "Configuración faltante", str(e))
        sys.exit(1)

    # Adaptadores concretos (intercambiables sin tocar el caso de uso ni la UI).
    transcriber = WhisperTranscriber(settings)
    selector = GeminiSelector(settings)
    renderer = FfmpegRenderer(settings)

    use_case = GenerateClipsUseCase(transcriber, selector, renderer)

    window = AutoClipApp(use_case)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
