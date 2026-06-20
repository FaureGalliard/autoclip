"""Adaptador de render basado en moviepy + ffmpeg. Implementa RendererPort.

Recorta cada clip, lo ajusta a vertical 9:16, le incrusta subtítulos y un
rótulo "Parte N", y lo escribe en la carpeta de salida.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import imageio_ffmpeg
from moviepy.editor import VideoFileClip

from autoclip.adapters.rendering.subtitles import build_clip_srt
from autoclip.config import Settings
from autoclip.domain.models import Clip, Transcription
from autoclip.domain.ports import RenderProgress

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
        self._settings.output_dir.mkdir(parents=True, exist_ok=True)
        self._settings.temp_dir.mkdir(parents=True, exist_ok=True)

        temp_video = self._settings.temp_dir / "temp_video.mp4"
        temp_srt = self._settings.temp_dir / "temp_subs.srt"

        outputs: list[Path] = []
        video = VideoFileClip(str(video_path))
        total = len(clips)

        try:
            for index, clip in enumerate(clips, start=1):
                if on_progress:
                    on_progress(index, total, clip)

                safe_title = self._clean_filename(clip.title or f"Clip_{index}")
                output_path = self._settings.output_dir / f"0{index}_{safe_title}.mp4"

                subclip = video.subclip(clip.start, clip.end)
                vertical = self._fit_vertical(subclip)
                vertical.write_videofile(
                    str(temp_video),
                    codec="libx264",
                    audio_codec="aac",
                    fps=self._settings.fps,
                    logger=None,
                )

                srt_content = build_clip_srt(
                    transcription.segments, clip.start, clip.end
                )
                has_subs = bool(srt_content)
                if has_subs:
                    temp_srt.write_text(srt_content, encoding="utf-8")

                self._burn_overlays(temp_video, temp_srt, output_path, index, has_subs)
                outputs.append(output_path)
        finally:
            video.close()
            temp_video.unlink(missing_ok=True)
            temp_srt.unlink(missing_ok=True)

        return outputs

    def _fit_vertical(self, clip):
        """Escala el clip al ancho objetivo y lo centra en un lienzo 9:16."""
        resized = clip.resize(width=self._settings.target_width)
        return resized.on_color(
            size=(self._settings.target_width, self._settings.target_height),
            color=(0, 0, 0),
            pos="center",
        )

    def _burn_overlays(
        self,
        source: Path,
        srt_path: Path,
        output: Path,
        part_num: int,
        has_subs: bool,
    ) -> None:
        """Incrusta rótulo "Parte N" y subtítulos con ffmpeg."""
        vf_filters = [
            f"drawtext=text='Parte {part_num}':fontcolor=white:fontsize=65:"
            f"x=(w-text_w)/2:y=250:box=1:boxcolor=black@0.6:boxborderw=15"
        ]
        if has_subs:
            safe_srt = str(srt_path).replace("\\", "/")
            vf_filters.append(f"subtitles={safe_srt}:force_style='{_SUBTITLE_STYLE}'")

        cmd = [
            self._ffmpeg,
            "-y",
            "-i", str(source),
            "-vf", ",".join(vf_filters),
            "-c:v", "libx264",
            "-c:a", "copy",
            str(output),
        ]
        subprocess.run(
            cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT
        )

    @staticmethod
    def _clean_filename(title: str) -> str:
        clean = _FILENAME_INVALID_RE.sub("", title)
        return _WHITESPACE_RE.sub(" ", clean).strip()
