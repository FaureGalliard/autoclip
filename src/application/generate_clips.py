"""Caso de uso principal: generar clips a partir de un video.

Orquesta transcripción → selección → render usando solo los ports del dominio.
No conoce Whisper, Gemini, ffmpeg ni Qt.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from domain.models import Clip
from domain.ports import (
    ClipSelectorPort,
    ProgressReporter,
    RendererPort,
    TranscriberPort,
)


@dataclass(frozen=True)
class GenerateClipsResult:
    success: bool
    message: str
    output_paths: list[Path] = field(default_factory=list)


class GenerateClipsUseCase:
    def __init__(
        self,
        transcriber: TranscriberPort,
        selector: ClipSelectorPort,
        renderer: RendererPort,
    ) -> None:
        self._transcriber = transcriber
        self._selector = selector
        self._renderer = renderer

    def execute(
        self,
        video_path: Path,
        progress: ProgressReporter,
        language: str | None = None,
    ) -> GenerateClipsResult:
        progress.report(5, "Cargando modelos de IA...")

        def on_transcribe(fraction: float) -> None:
            percent = int(fraction * 100)
            progress.report(10 + int(fraction * 50), f"Transcribiendo audio... {percent}%")

        transcription = self._transcriber.transcribe(
            video_path, language=language, on_progress=on_transcribe
        )

        progress.report(65, "Analizando mejores momentos con Gemini...")
        clips = self._selector.select(transcription)

        if not clips:
            return GenerateClipsResult(success=False, message="No se encontraron clips.")

        def on_render(index: int, total: int, clip: Clip) -> None:
            progress.report(85, f"Renderizando clip {index}/{total}: {clip.title}")

        outputs = self._renderer.render(
            video_path, clips, transcription, on_progress=on_render
        )

        progress.report(100, "¡Finalizado!")
        return GenerateClipsResult(
            success=True,
            message="Proceso completo. Revisa la carpeta 'clips_generados'.",
            output_paths=outputs,
        )
