"""Punto de entrada y composition root de AutoClip.

Aquí se construyen las implementaciones concretas (adaptadores) y se "cablean"
al caso de uso. Es el único lugar que conoce todas las piezas a la vez.
"""
import sys

from PyQt6.QtWidgets import QApplication, QMessageBox

from autoclip.adapters.rendering.ffmpeg_renderer import FfmpegRenderer
from autoclip.adapters.selection.gemini_selector import GeminiSelector
from autoclip.adapters.transcription.whisper_transcriber import WhisperTranscriber
from autoclip.application.generate_clips import GenerateClipsUseCase
from autoclip.config import Settings
from autoclip.ui.app import AutoClipApp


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
