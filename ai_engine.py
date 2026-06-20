from google import genai
from faster_whisper import WhisperModel
from dotenv import load_dotenv
import os
import json
import re

load_dotenv()

class AIEngine:
    def __init__(self):
        # --- CONFIGURACIÓN DE API KEY ---
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Falta GEMINI_API_KEY. Crea un archivo .env con "
                "GEMINI_API_KEY=tu_api_key (ver .env.example)."
            )

        self.client = genai.Client(api_key=self.api_key)
        self.gemini_model_name = 'gemini-2.5-flash' 

        self.model_size = "small"
        self.device = "cpu"
        self.compute_type = "int8"
        self.model_whisper = None

    def load_whisper(self):
        if self.model_whisper is None:
            os.makedirs("models", exist_ok=True)
            self.model_whisper = WhisperModel(
                self.model_size, 
                device=self.device, 
                compute_type=self.compute_type,
                download_root="models"
            )

    def format_timestamp(self, seconds):
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds - int(seconds)) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

    # Añadimos 'progress_callback' para enviar el progreso en vivo
    def transcribe_video(self, video_path, progress_callback=None):
        # El modelo ya fue cargado por load_whisper() antes de llamar aquí.
        # Whisper devuelve un generador (segments) y la información del video (info)
        segments, info = self.model_whisper.transcribe(video_path, beam_size=5, language="es")
        
        full_text_for_gemini = ""
        srt_content = ""
        total_duration = info.duration # Duración total en segundos
        
        for index, segment in enumerate(segments):
            start = round(segment.start, 2)
            end = round(segment.end, 2)
            text = segment.text.strip()
            
            full_text_for_gemini += f"[{start}s - {end}s] {text}\n"
            
            srt_content += f"{index + 1}\n"
            srt_content += f"{self.format_timestamp(start)} --> {self.format_timestamp(end)}\n"
            srt_content += f"{text}\n\n"
            
            # Avisamos a la UI en qué segundo vamos respecto al total
            if progress_callback and total_duration > 0:
                progress_callback(end, total_duration)
            
        os.makedirs("temp", exist_ok=True)
        with open("temp/subtitulos_globales.srt", "w", encoding="utf-8") as f:
            f.write(srt_content)
            
        return full_text_for_gemini

    def get_clips_from_gemini(self, transcription_text):
        prompt = f"""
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
          {{"start": 0.0, "end": 75.5, "title": "Parte 1 - Introducción"}},
          {{"start": 75.5, "end": 145.0, "title": "Parte 2 - Desarrollo"}}
        ]

        TRANSCRIPCIÓN:
        {transcription_text}
        """

        response = self.client.models.generate_content(
            model=self.gemini_model_name,
            contents=prompt
        )
        
        clean_json = re.sub(r'```json\n?|```', '', response.text).strip()
        
        try:
            return json.loads(clean_json)
        except Exception as e:
            print(f"Error parseando JSON de Gemini: {e}")
            return []