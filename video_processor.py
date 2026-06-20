from moviepy.editor import VideoFileClip
import os
import re
import subprocess
import imageio_ffmpeg

class VideoProcessor:
    def __init__(self):
        self.ffmpeg_path = imageio_ffmpeg.get_ffmpeg_exe()

    def clean_filename(self, title):
        clean_title = re.sub(r'[\\/*?:"<>|]', "", title)
        return re.sub(r'\s+', ' ', clean_title).strip()

    def fit_to_916(self, clip):
        target_w = 1080
        target_h = 1920
        clip_resized = clip.resize(width=target_w)
        return clip_resized.on_color(
            size=(target_w, target_h), 
            color=(0, 0, 0), pos='center'
        )

    def parse_time(self, time_str):
        h, m, s_ms = time_str.split(':')
        s, ms = s_ms.split(',')
        return int(h)*3600 + int(m)*60 + int(s) + int(ms)/1000.0

    def format_time(self, seconds):
        if seconds < 0: seconds = 0
        h = int(seconds // 3600)
        m = int((seconds % 3600) // 60)
        s = int(seconds % 60)
        ms = int((seconds - int(seconds)) * 1000)
        return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

    def generate_clip_srt(self, global_srt_path, clip_start, clip_end, output_srt_path):
        if not os.path.exists(global_srt_path):
            return False

        with open(global_srt_path, "r", encoding="utf-8") as f:
            content = f.read()

        blocks = content.strip().split('\n\n')
        new_blocks = []
        counter = 1

        for block in blocks:
            lines = block.split('\n')
            if len(lines) >= 3:
                times = lines[1].split(' --> ')
                if len(times) == 2:
                    start_t = self.parse_time(times[0])
                    end_t = self.parse_time(times[1])

                    if start_t < clip_end and end_t > clip_start:
                        new_start = max(0, start_t - clip_start)
                        new_end = min(clip_end - clip_start, end_t - clip_start)

                        new_block = f"{counter}\n{self.format_time(new_start)} --> {self.format_time(new_end)}\n{chr(10).join(lines[2:])}"
                        new_blocks.append(new_block)
                        counter += 1

        with open(output_srt_path, "w", encoding="utf-8") as f:
            f.write('\n\n'.join(new_blocks) + '\n')
        
        return True

    def process_clips(self, video_path, clips_data, output_folder="clips_generados", progress_callback=None):
        if not os.path.exists(output_folder):
            os.makedirs(output_folder)
            
        os.makedirs("temp", exist_ok=True)

        temp_video = os.path.join("temp", "temp_video.mp4")
        temp_srt = os.path.join("temp", "temp_subs.srt")
        global_srt_path = os.path.join("temp", "subtitulos_globales.srt")

        try:
            video = VideoFileClip(video_path)
            total_clips = len(clips_data)
            
            for index, clip_info in enumerate(clips_data):
                part_num = index + 1
                start_time = clip_info.get("start")
                end_time = clip_info.get("end")
                safe_title = self.clean_filename(clip_info.get("title", f"Clip_{part_num}"))
                output_filename = os.path.join(output_folder, f"0{part_num}_{safe_title}.mp4")
                
                # Reportar progreso a la UI
                if progress_callback:
                    progress_callback(f"Renderizando clip {part_num}/{total_clips}: {safe_title}")
                
                print(f"🎬 Preparando Parte {part_num} ({start_time}s - {end_time}s)...")
                
                subclip = video.subclip(start_time, end_time)
                subclip_vertical = self.fit_to_916(subclip)
                
                subclip_vertical.write_videofile(
                    temp_video, 
                    codec="libx264", 
                    audio_codec="aac",
                    fps=30,
                    logger=None
                )
                
                has_subs = self.generate_clip_srt(global_srt_path, start_time, end_time, temp_srt)
                
                vf_filters = []
                vf_filters.append(f"drawtext=text='Parte {part_num}':fontcolor=white:fontsize=65:x=(w-text_w)/2:y=250:box=1:boxcolor=black@0.6:boxborderw=15")
                
                if has_subs and os.path.exists(temp_srt):
                    safe_temp_srt = temp_srt.replace('\\', '/')
                    vf_filters.append(f"subtitles={safe_temp_srt}:force_style='FontSize=13,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=3,Outline=0,Shadow=0,MarginV=500'")

                filter_str = ",".join(vf_filters)

                cmd = [
                    self.ffmpeg_path,
                    "-y",
                    "-i", temp_video,
                    "-vf", filter_str,
                    "-c:v", "libx264",
                    "-c:a", "copy",
                    output_filename
                ]
                
                subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
                
            video.close()
            
            if os.path.exists(temp_video): os.remove(temp_video)
            if os.path.exists(temp_srt): os.remove(temp_srt)
            
            return True
            
        except Exception as e:
            print(f"❌ Error al procesar el video: {e}")
            return False