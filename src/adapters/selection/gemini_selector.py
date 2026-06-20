"""Adaptador de selección de clips basado en Google Gemini. Implementa ClipSelectorPort."""
from __future__ import annotations

import json
import re

from google import genai

from autoclip.adapters.selection.prompts import build_clip_selection_prompt
from autoclip.config import Settings
from autoclip.domain.models import Clip, Transcription

_JSON_FENCE_RE = re.compile(r"```json\n?|```")


class GeminiSelector:
    def __init__(self, settings: Settings) -> None:
        self._client = genai.Client(api_key=settings.gemini_api_key)
        self._model = settings.gemini_model

    def select(self, transcription: Transcription) -> list[Clip]:
        prompt = build_clip_selection_prompt(transcription.as_prompt_text)
        response = self._client.models.generate_content(
            model=self._model, contents=prompt
        )

        clean_json = _JSON_FENCE_RE.sub("", response.text).strip()
        try:
            raw_clips = json.loads(clean_json)
        except (json.JSONDecodeError, TypeError) as e:
            print(f"Error parseando JSON de Gemini: {e}")
            return []

        return [clip for clip in (self._to_clip(i, c) for i, c in enumerate(raw_clips)) if clip]

    @staticmethod
    def _to_clip(index: int, raw: dict) -> Clip | None:
        """Valida y convierte un dict crudo en un Clip; descarta los inválidos."""
        try:
            start = float(raw["start"])
            end = float(raw["end"])
        except (KeyError, TypeError, ValueError):
            return None
        if end <= start:
            return None
        title = str(raw.get("title") or f"Parte {index + 1}")
        return Clip(start=start, end=end, title=title)
