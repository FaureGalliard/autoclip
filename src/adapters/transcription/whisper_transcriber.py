"""Adaptador de transcripción basado en faster-whisper. Implementa TranscriberPort."""
from __future__ import annotations

from pathlib import Path

from faster_whisper import WhisperModel

from autoclip.config import Settings
from autoclip.domain.models import Segment, Transcription
from autoclip.domain.ports import TranscribeProgress


class WhisperTranscriber:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._model: WhisperModel | None = None

    def _load(self) -> WhisperModel:
        """Carga perezosa e idempotente del modelo (solo la primera vez)."""
        if self._model is None:
            self._settings.models_dir.mkdir(parents=True, exist_ok=True)
            self._model = WhisperModel(
                self._settings.whisper_model_size,
                device=self._settings.whisper_device,
                compute_type=self._settings.whisper_compute_type,
                download_root=str(self._settings.models_dir),
            )
        return self._model

    def transcribe(
        self, video_path: Path, on_progress: TranscribeProgress | None = None
    ) -> Transcription:
        model = self._load()
        segments_gen, info = model.transcribe(
            str(video_path),
            beam_size=self._settings.whisper_beam_size,
            language=self._settings.whisper_language,
        )

        segments: list[Segment] = []
        for seg in segments_gen:
            segments.append(
                Segment(
                    start=round(seg.start, 2),
                    end=round(seg.end, 2),
                    text=seg.text.strip(),
                )
            )
            if on_progress and info.duration > 0:
                on_progress(min(seg.end / info.duration, 1.0))

        return Transcription(segments=segments, duration=info.duration)
