"""Adaptador de transcripción basado en faster-whisper. Implementa TranscriberPort."""
from __future__ import annotations

from pathlib import Path

from faster_whisper import WhisperModel

from config import Settings
from domain.models import Segment, Transcription
from domain.ports import TranscribeProgress


class WhisperTranscriber:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._model: WhisperModel | None = None

    def _load(self) -> WhisperModel:
        """Carga perezosa e idempotente del modelo (solo la primera vez)."""
        if self._model is None:
            self._settings.models_dir.mkdir(parents=True, exist_ok=True)
            device, compute_type = self._resolve_device()
            self._model = self._build_model(device, compute_type)
        return self._model

    def _build_model(self, device: str, compute_type: str) -> WhisperModel:
        """Crea el modelo; si la GPU falla (sin CUDA/cuDNN), cae a CPU."""
        try:
            return WhisperModel(
                self._settings.whisper_model_size,
                device=device,
                compute_type=compute_type,
                download_root=str(self._settings.models_dir),
            )
        except Exception as e:  # noqa: BLE001 - degradamos a CPU ante cualquier fallo de GPU
            if device == "cpu":
                raise
            print(f"No se pudo iniciar Whisper en '{device}' ({e}). Usando CPU.")
            return WhisperModel(
                self._settings.whisper_model_size,
                device="cpu",
                compute_type="int8",
                download_root=str(self._settings.models_dir),
            )

    def _resolve_device(self) -> tuple[str, str]:
        """Traduce 'auto' a un device/compute_type concretos."""
        device = self._settings.whisper_device
        if device == "auto":
            device = "cuda" if self._cuda_available() else "cpu"

        compute_type = self._settings.whisper_compute_type
        if compute_type == "auto":
            compute_type = "float16" if device == "cuda" else "int8"

        return device, compute_type

    @staticmethod
    def _cuda_available() -> bool:
        """Detecta GPUs CUDA vía ctranslate2 (backend de faster-whisper)."""
        try:
            from ctranslate2 import get_cuda_device_count

            return get_cuda_device_count() > 0
        except Exception:  # noqa: BLE001 - sin CUDA disponible
            return False

    def transcribe(
        self,
        video_path: Path,
        language: str | None = None,
        on_progress: TranscribeProgress | None = None,
    ) -> Transcription:
        model = self._load()
        segments_gen, info = model.transcribe(
            str(video_path),
            beam_size=self._settings.whisper_beam_size,
            language=language or self._settings.whisper_language,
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
