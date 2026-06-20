"""Configuración central de la aplicación.

Única fuente de verdad para rutas, credenciales y parámetros de los motores.
Las capas de dominio y aplicación reciben una instancia de `Settings`; ninguna
otra parte del código debería leer variables de entorno directamente.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    # --- Gemini ---
    gemini_api_key: str
    gemini_model: str = "gemini-2.5-flash"

    # --- Whisper ---
    # device/compute "auto" => GPU (cuda/float16) si está disponible, si no CPU (int8).
    whisper_model_size: str = "small"
    whisper_device: str = "auto"
    whisper_compute_type: str = "auto"
    whisper_language: str = "es"
    whisper_beam_size: int = 5

    # --- Video ---
    target_width: int = 1080
    target_height: int = 1920
    fps: int = 30

    # --- Rutas ---
    base_dir: Path = Path.cwd()

    @property
    def models_dir(self) -> Path:
        return self.base_dir / "models"

    @property
    def temp_dir(self) -> Path:
        return self.base_dir / "temp"

    @property
    def output_dir(self) -> Path:
        return self.base_dir / "clips_generados"

    @classmethod
    def from_env(cls) -> "Settings":
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError(
                "Falta GEMINI_API_KEY. Crea un archivo .env en la raíz con "
                "GEMINI_API_KEY=tu_api_key."
            )
        return cls(
            gemini_api_key=api_key,
            whisper_device=os.getenv("WHISPER_DEVICE", "auto"),
            whisper_compute_type=os.getenv("WHISPER_COMPUTE_TYPE", "auto"),
        )
