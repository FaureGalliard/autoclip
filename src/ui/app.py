"""Ventana principal de AutoClip. Recibe el caso de uso ya construido."""
from __future__ import annotations

from PyQt6.QtCore import (
    QEasingCurve,
    QPropertyAnimation,
    Qt,
    QTimer,
)
from PyQt6.QtWidgets import (
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from autoclip.application.generate_clips import GenerateClipsUseCase
from autoclip.ui.styles import STYLE_SHEET
from autoclip.ui.worker import GenerateClipsWorker

_SPINNER_FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]


class AutoClipApp(QMainWindow):
    def __init__(self, use_case: GenerateClipsUseCase) -> None:
        super().__init__()
        self._use_case = use_case
        self.is_processing = False
        self.current_status_msg = "Listo para empezar"
        self.spinner_idx = 0

        self._init_ui()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_spinner)
        self.timer.start(100)

    def _init_ui(self) -> None:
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

        footer = QLabel(
            'Desarrollado por <a href="https://github.com/fauregalliard" '
            'style="color:#445ade; text-decoration:none; font-weight:bold;">fauregalliard</a>'
        )
        footer.setOpenExternalLinks(True)
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        footer.setStyleSheet("font-size: 12px; color: #95a5a6;")
        layout.addWidget(footer)

    def browse_file(self) -> None:
        filename, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar Video", "", "Videos (*.mp4 *.mkv *.avi)"
        )
        if filename:
            self.file_path_input.setText(filename)

    def update_spinner(self) -> None:
        if self.is_processing:
            frame = _SPINNER_FRAMES[self.spinner_idx]
            self.status_label.setText(f"{frame} {self.current_status_msg}")
            self.spinner_idx = (self.spinner_idx + 1) % len(_SPINNER_FRAMES)

    def update_status(self, val: int, msg: str) -> None:
        self.current_status_msg = msg
        if "%" not in msg:
            self.log_output.append(f"> {msg}")

        self.anim = QPropertyAnimation(self.p_bar, b"value")
        self.anim.setDuration(600)
        self.anim.setStartValue(self.p_bar.value())
        self.anim.setEndValue(val)
        self.anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.anim.start()

    def start_processing(self) -> None:
        path = self.file_path_input.text()
        if not path:
            return

        self.is_processing = True
        self.btn_start.setEnabled(False)
        self.btn_browse.setEnabled(False)
        self.log_output.clear()

        self.worker = GenerateClipsWorker(self._use_case, path)
        self.worker.progress.connect(self.update_status)
        self.worker.finished.connect(self.on_done)
        self.worker.start()

    def on_done(self, success: bool, msg: str) -> None:
        self.is_processing = False
        icon = "✅" if success else "⚠️"
        self.status_label.setText(f"{icon} {msg}")
        self.btn_start.setEnabled(True)
        self.btn_browse.setEnabled(True)
        self.log_output.append(f"\nFinalizado: {msg}")
