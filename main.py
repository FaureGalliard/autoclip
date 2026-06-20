import sys
import os

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QFileDialog,
    QLineEdit, QProgressBar, QTextEdit
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QPropertyAnimation, QEasingCurve, QTimer

from ai_engine import AIEngine
from video_processor import VideoProcessor

# --- Estilos QSS Premium ---
STYLE_SHEET = """
    QMainWindow { background-color: #f4f6f9; }
    QWidget { font-family: 'Segoe UI', system-ui, sans-serif; color: #2c3e50; }
    QLabel#Title { color: #2c3e50; font-size: 28px; font-weight: 800; margin-bottom: 5px; }
    QLabel#Subtitle { color: #7f8c8d; font-size: 14px; margin-bottom: 15px; }
    QLineEdit { border: 2px solid #dcdde1; border-radius: 8px; padding: 10px; background-color: #ffffff; font-size: 13px;}
    QLineEdit:focus { border: 2px solid #445ade; }
    QPushButton { background-color: #2c3e50; color: white; border-radius: 8px; padding: 10px 20px; font-weight: bold; font-size: 13px; transition: 0.3s;}
    QPushButton:hover { background-color: #34495e; }
    QPushButton:disabled { background-color: #bdc3c7; color: #7f8c8d; }
    QPushButton#PrimaryBtn { background-color: #445ade; font-size: 14px; padding: 12px;}
    QPushButton#PrimaryBtn:hover { background-color: #3548b1; }
    QPushButton#PrimaryBtn:disabled { background-color: #a4b0f5; color: white; }
    
    QProgressBar { 
        border: 1px solid #dcdde1; 
        border-radius: 10px; 
        text-align: center; 
        background-color: #e1e8ed; 
        height: 24px; 
        color: #2c3e50;
        font-weight: bold;
    }
    QProgressBar::chunk { 
        background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #445ade, stop:1 #6b82ff); 
        border-radius: 9px; 
    }
    
    QTextEdit { border: 1px solid #dcdde1; background-color: #ffffff; border-radius: 8px; font-family: 'Consolas', monospace; font-size: 12px; color: #4a5568; padding: 10px;}
"""

class ProcessThread(QThread):
    finished = pyqtSignal(str)
    progress = pyqtSignal(int, str)

    def __init__(self, video_path):
        super().__init__()
        self.video_path = video_path

    def run(self):
        try:
            os.makedirs("temp", exist_ok=True)
            engine = AIEngine()
            processor = VideoProcessor()
            
            self.progress.emit(5, "Cargando modelos de IA...")
            engine.load_whisper()
            
            # Callback para Whisper
            def whisper_cb(current_sec, total_sec):
                percent = int((current_sec / total_sec) * 100)
                mapped_progress = 10 + int((percent / 100) * 50)
                self.progress.emit(mapped_progress, f"Transcribiendo audio... {percent}%")
            
            full_text = engine.transcribe_video(self.video_path, progress_callback=whisper_cb)
            
            with open("temp/transcription.txt", "w", encoding="utf-8") as f:
                f.write(full_text)
            
            self.progress.emit(65, "Analizando mejores momentos con Gemini...")
            clips = engine.get_clips_from_gemini(full_text)
            
            if not clips:
                self.finished.emit("No se encontraron clips.")
                return

            # Callback para el procesamiento de Video
            def video_cb(msg):
                # Mantener la barra en el tramo final mientras procesa cada clip
                self.progress.emit(85, msg)

            success = processor.process_clips(self.video_path, clips, progress_callback=video_cb)
            
            if success:
                self.progress.emit(100, "¡Finalizado!")
                self.finished.emit("Proceso completo. Revisa la carpeta 'clips_generados'.")
            else:
                self.finished.emit("Error en el recorte de video.")
                
        except Exception as e:
            self.progress.emit(0, "Error en el sistema")
            self.finished.emit(f"Falló: {str(e)}")

class AutoClipApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.is_processing = False
        self.current_status_msg = "Listo para empezar"
        self.spinner_frames = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        self.spinner_idx = 0
        
        self.init_ui()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_spinner)
        self.timer.start(100)

    def init_ui(self):
        self.setWindowTitle("AutoClip")
        self.setFixedSize(650, 600)
        self.setStyleSheet(STYLE_SHEET)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(40, 30, 40, 20)
        layout.setSpacing(15)

        title_label = QLabel("AutoClip")
        title_label.setObjectName("Title")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        
        layout.addWidget(title_label)

        layout.addWidget(QLabel("<b>Video original:</b>"))
        file_layout = QHBoxLayout()
        self.file_path_input = QLineEdit()
        self.file_path_input.setReadOnly(True)
        self.btn_browse = QPushButton("Explorar")
        self.btn_browse.clicked.connect(self.browse_file)
        file_layout.addWidget(self.file_path_input)
        file_layout.addWidget(self.btn_browse)
        layout.addLayout(file_layout)

        self.p_bar = QProgressBar()
        self.p_bar.setFormat("%p%")
        self.p_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.p_bar)

        self.status_label = QLabel(self.current_status_msg)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #7f8c8d; font-weight: bold;")
        layout.addWidget(self.status_label)

        self.btn_start = QPushButton(" GENERAR CLIPS")
        self.btn_start.setObjectName("PrimaryBtn")
        self.btn_start.clicked.connect(self.start_processing)
        layout.addWidget(self.btn_start)

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        layout.addWidget(self.log_output)

        # Footer con tu crédito
        footer = QLabel('Desarrollado por <a href="https://github.com/fauregalliard" style="color:#445ade; text-decoration:none; font-weight:bold;">fauregalliard</a>')
        footer.setOpenExternalLinks(True)
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("font-size: 12px; color: #95a5a6;")
        layout.addWidget(footer)

    def browse_file(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Seleccionar Video", "", "Videos (*.mp4 *.mkv *.avi)")
        if filename:
            self.file_path_input.setText(filename)

    def update_spinner(self):
        if self.is_processing:
            frame = self.spinner_frames[self.spinner_idx]
            self.status_label.setText(f"{frame} {self.current_status_msg}")
            self.spinner_idx = (self.spinner_idx + 1) % len(self.spinner_frames)

    def update_status(self, val, msg):
        self.current_status_msg = msg
        if "%" not in msg:
            self.log_output.append(f"> {msg}")

        self.anim = QPropertyAnimation(self.p_bar, b"value")
        self.anim.setDuration(600)
        self.anim.setStartValue(self.p_bar.value())
        self.anim.setEndValue(val)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anim.start()

    def start_processing(self):
        path = self.file_path_input.text()
        if not path: return
        
        self.is_processing = True
        self.btn_start.setEnabled(False)
        self.btn_browse.setEnabled(False)
        self.log_output.clear()
        
        self.thread = ProcessThread(path)
        self.thread.progress.connect(self.update_status)
        self.thread.finished.connect(self.on_done)
        self.thread.start()

    def on_done(self, msg):
        self.is_processing = False
        self.status_label.setText(f"✅ {msg}")
        self.btn_start.setEnabled(True)
        self.btn_browse.setEnabled(True)
        self.log_output.append(f"\nFinalizado: {msg}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = AutoClipApp()
    win.show()
    sys.exit(app.exec())