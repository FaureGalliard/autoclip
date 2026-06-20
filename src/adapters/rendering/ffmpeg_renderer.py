"""Adaptador de render basado en ffmpeg. Implementa RendererPort.

Cada clip se genera en UNA sola pasada de ffmpeg: recorta (-ss/-t), escala y
rellena a vertical 9:16, e incrusta el rótulo "Parte N" y los subtítulos.
(Antes se hacían dos codificaciones: moviepy a un temporal + ffmpeg encima.)
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import imageio_ffmpeg

from adapters.rendering.subtitles import build_clip_srt
from config import Settings
from domain.models import Clip, Transcription
from domain.ports import RenderProgress

_FILENAME_INVALID_RE = re.compile(r'[\\/*?:"<>|]')
_WHITESPACE_RE = re.compile(r"\s+")

_SUBTITLE_STYLE = (
    "FontSize=13,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
    "BorderStyle=3,Outline=0,Shadow=0,MarginV=500"
)


class FfmpegRenderer:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

    def render(
        self,
        video_path: Path,
        clips: list[Clip],
        transcription: Transcription,
        on_progress: RenderProgress | None = None,
    ) -> list[Path]:
        video_path = Path(video_path)
        self._settings.output_dir.mkdir(parents=True, exist_ok=True)
        self._settings.temp_dir.mkdir(parents=True, exist_ok=True)

        temp_srt = self._settings.temp_dir / "temp_subs.srt"
        outputs: list[Path] = []
        total = len(clips)

        try:
            for index, clip in enumerate(clips, start=1):
                if on_progress:
                    on_progress(index, total, clip)

                safe_title = self._clean_filename(clip.title or f"Clip_{index}")
                output_path = self._settings.output_dir / f"0{index}_{safe_title}.mp4"

                srt_content = build_clip_srt(
                    transcription.segments, clip.start, clip.end
                )
                if srt_content:
                    temp_srt.write_text(srt_content, encoding="utf-8")
                    srt_for_clip = temp_srt
                else:
                    srt_for_clip = None

                self._render_clip(video_path, clip, index, output_path, srt_for_clip)
                outputs.append(output_path)
        finally:
            temp_srt.unlink(missing_ok=True)

        return outputs

    def _render_clip(
        self,
        video_path: Path,
        clip: Clip,
        part_num: int,
        output: Path,
        srt_path: Path | None,
    ) -> None:
        duration = clip.end - clip.start
        w, h = self._settings.target_width, self._settings.target_height

        vf_filters = [
            f"scale={w}:-2",
            f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=black",
            f"drawtext=text='Parte {part_num}':fontcolor=white:fontsize=65:"
            f"x=(w-text_w)/2:y=250:box=1:boxcolor=black@0.6:boxborderw=15",
        ]
        if srt_path is not None:
            # Ruta RELATIVA al cwd (la carpeta temp); evita el problema de escapar
            # los ':' de una ruta absoluta de Windows (C:\) en el filtro subtitles.
            vf_filters.append(
                f"subtitles={srt_path.name}:force_style='{_SUBTITLE_STYLE}'"
            )

        cmd = [
            self._ffmpeg,
            "-y",
            "-ss", f"{clip.start}",      # seek rápido y preciso al inicio del clip
            "-i", str(video_path.resolve()),
            "-t", f"{duration}",         # duración del clip
            "-vf", ",".join(vf_filters),
            "-c:v", "libx264",
            "-c:a", "aac",
            "-r", str(self._settings.fps),
            str(output.resolve()),
        ]

        # cwd en temp/ para que la ruta relativa del .srt sea válida.
        result = subprocess.run(
            cmd, capture_output=True, text=True, cwd=str(self._settings.temp_dir)
        )
        if result.returncode != 0:
            tail = (result.stderr or "").strip()[-1500:]
            raise RuntimeError(
                f"ffmpeg falló al renderizar el clip {part_num}.\n{tail}"
            )

    @staticmethod
    def _clean_filename(title: str) -> str:
        clean = _FILENAME_INVALID_RE.sub("", title)
        return _WHITESPACE_RE.sub(" ", clean).strip()
