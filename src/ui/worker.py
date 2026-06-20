"""Hilo de trabajo Qt. Adapta el caso de uso a señales y actúa como ProgressReporter."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QThread, Signal

from application.generate_clips import GenerateClipsUseCase


class GenerateClipsWorker(QThread):
    progress = Signal(int, str)          # (porcentaje, mensaje)
    finished = Signal(bool, str)         # (éxito, mensaje final)

    def __init__(
        self, use_case: GenerateClipsUseCase, video_path: str, language: str
    ) -> None:
        super().__init__()
        self._use_case = use_case
        self._video_path = video_path
        self._language = language

    # --- ProgressReporter ---
    def report(self, percent: int, message: str) -> None:
        self.progress.emit(percent, message)

    def run(self) -> None:
        try:
            result = self._use_case.execute(
                Path(self._video_path), progress=self, language=self._language
            )
            self.finished.emit(result.success, result.message)
        except Exception as e:  # noqa: BLE001 - reportamos cualquier fallo a la UI
            self.progress.emit(0, "Error en el sistema")
            self.finished.emit(False, f"Falló: {e}")
