"""Prompts para el selector de clips. Aislados del cliente de la API."""
from __future__ import annotations

_CLIP_SELECTION_TEMPLATE = """
Eres un editor experto en contenido para TikTok, Reels y Shorts.
Tu tarea es dividir TODO el video en clips consecutivos optimizados para redes sociales.

OBJETIVO:
- Cubrir el 100% del contenido del video sin dejar espacios.
- Dividir el contenido en clips naturales basados en cambios de tema.

CRITERIOS DE DURACIÓN Y CORTE:
- CADA CLIP DEBE DURAR ENTRE 60 Y 90 SEGUNDOS. ¡Prohibido hacer clips de 30 segundos!
- El último clip puede ser más corto solo si es el final absoluto del video.

REGLAS IMPORTANTES:
1. Los clips deben ser CONTIGUOS (el siguiente empieza donde termina el anterior).
2. No debe haber huecos ni solapamientos en el tiempo.
3. La suma de todos los clips debe cubrir TODO el video de principio a fin.

FORMATO DE RESPUESTA ESPERADO (JSON):
[
  {"start": 0.0, "end": 75.5, "title": "Parte 1 - Introducción"},
  {"start": 75.5, "end": 145.0, "title": "Parte 2 - Desarrollo"}
]

TRANSCRIPCIÓN:
__TRANSCRIPTION__
"""


def build_clip_selection_prompt(transcription_text: str) -> str:
    return _CLIP_SELECTION_TEMPLATE.replace("__TRANSCRIPTION__", transcription_text)
