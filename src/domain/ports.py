"""Ports: contratos que definen QUÉ hace cada pieza, no CÓMO.

Los adaptadores concretos (Whisper, Gemini, ffmpeg, Qt) implementan estos
protocolos. La capa de aplicación depende solo de estas interfaces, nunca de
las implementaciones.
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable, Protocol

from domain.models import Clip, Transcription

# Callback de progreso de transcripción: recibe una fracción 0.0–1.0.
TranscribeProgress = Callable[[float], None]

# Callback de progreso de render: (indice_actual, total, clip).
RenderProgress = Callable[[int, int, Clip], None]


class TranscriberPort(Protocol):
    """Convierte un video en una transcripción con timestamps."""

    def transcribe(
        self,
        video_path: Path,
        language: str | None = None,
        on_progress: TranscribeProgress | None = None,
    ) -> Transcription: ...


class ClipSelectorPort(Protocol):
    """Decide cómo trocear la transcripción en clips."""

    def select(self, transcription: Transcription) -> list[Clip]: ...


class RendererPort(Protocol):
    """Renderiza los clips finales a archivos de video."""

    def render(
        self,
        video_path: Path,
        clips: list[Clip],
        transcription: Transcription,
        on_progress: RenderProgress | None = None,
    ) -> list[Path]: ...


class ProgressReporter(Protocol):
    """Recibe el progreso global del caso de uso (lo implementa la UI)."""

    def report(self, percent: int, message: str) -> None: ...
