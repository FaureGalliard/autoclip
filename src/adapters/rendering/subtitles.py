"""Generación de subtítulos .srt por clip a partir de los segmentos del dominio.

Reemplaza el antiguo round-trip (escribir SRT global → releer → re-parsear):
ahora los subtítulos de cada clip se construyen en memoria desde la Transcription.
"""
from __future__ import annotations

from autoclip.domain.models import Segment


def _format_srt_time(seconds: float) -> str:
    if seconds < 0:
        seconds = 0
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds - int(seconds)) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"


def build_clip_srt(
    segments: list[Segment], clip_start: float, clip_end: float
) -> str:
    """Devuelve el contenido SRT (tiempos relativos al inicio del clip).

    Cadena vacía si ningún segmento cae dentro de la ventana del clip.
    """
    blocks: list[str] = []
    counter = 1

    for seg in segments:
        if seg.start < clip_end and seg.end > clip_start:
            new_start = max(0.0, seg.start - clip_start)
            new_end = min(clip_end - clip_start, seg.end - clip_start)
            blocks.append(
                f"{counter}\n"
                f"{_format_srt_time(new_start)} --> {_format_srt_time(new_end)}\n"
                f"{seg.text}"
            )
            counter += 1

    if not blocks:
        return ""
    return "\n\n".join(blocks) + "\n"
