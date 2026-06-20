"""Modelos de dominio: estructuras puras, sin dependencias de librerías."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Segment:
    """Un fragmento de transcripción con sus tiempos (en segundos)."""

    start: float
    end: float
    text: str


@dataclass(frozen=True)
class Transcription:
    """Transcripción completa del video."""

    segments: list[Segment]
    duration: float

    @property
    def as_prompt_text(self) -> str:
        """Texto con timestamps, listo para enviar al selector de clips."""
        return "\n".join(
            f"[{s.start}s - {s.end}s] {s.text}" for s in self.segments
        )


@dataclass(frozen=True)
class Clip:
    """Un clip propuesto: ventana temporal + título."""

    start: float
    end: float
    title: str
