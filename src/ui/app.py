"""Ventana principal de AutoClip. Recibe el caso de uso ya construido."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import (
    QEasingCurve,
    QEvent,
    QPropertyAnimation,
    Qt,
    QTimer,
    QTranslator,
)
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from application.generate_clips import GenerateClipsUseCase
from ui.drop_zone import DropZone
from ui.styles import STYLE_SHEET
from ui.worker import GenerateClipsWorker

_SPINNER_FRAMES = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]

# Idiomas de transcripción soportados (etiqueta visible -> código Whisper).
_TRANSCRIPTION_LANGUAGES = {
    "Español": "es",
    "English": "en",
    "Português": "pt",
    "Français": "fr",
    "Italiano": "it",
    "Deutsch": "de",
}

# Idiomas de la interfaz (etiqueta -> código). "es" es el idioma fuente (sin .qm).
_UI_LANGUAGES = {
    "Es": "es",
    "En": "en",
}

# Carpeta con los .qm compilados.
_I18N_DIR = Path(__file__).resolve().parent / "i18n"


class AutoClipApp(QMainWindow):
    def __init__(self, use_case: GenerateClipsUseCase) -> None:
        super().__init__()
        self._use_case = use_case
        self.is_processing = False
        self.current_status_msg = ""
        self.spinner_idx = 0
        self._translator: QTranslator | None = None

        self._init_ui()
        self._retranslate()

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_spinner)
        self.timer.start(100)

    def _init_ui(self) -> None:
        self.setFixedSize(650, 600)
        self.setStyleSheet(STYLE_SHEET)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(40, 30, 40, 20)
        layout.setSpacing(15)

        # Selector de idioma de la interfaz (arriba a la derecha).
        ui_lang_row = QHBoxLayout()
        self.lbl_ui_lang = QLabel()
        self.ui_lang_combo = QComboBox()
        for label, code in _UI_LANGUAGES.items():
            self.ui_lang_combo.addItem(label, code)
        self.ui_lang_combo.currentIndexChanged.connect(self._on_ui_language_changed)
        ui_lang_row.addStretch()
        ui_lang_row.addWidget(self.lbl_ui_lang)
        ui_lang_row.addWidget(self.ui_lang_combo)
        layout.addLayout(ui_lang_row)

        title_label = QLabel("AutoClip")
        title_label.setObjectName("Title")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        self.lbl_video = QLabel()
        layout.addWidget(self.lbl_video)
        self.drop_zone = DropZone()
        layout.addWidget(self.drop_zone)

        self.lbl_audio = QLabel()
        layout.addWidget(self.lbl_audio)
        self.lang_combo = QComboBox()
        for label, code in _TRANSCRIPTION_LANGUAGES.items():
            self.lang_combo.addItem(label, code)
        layout.addWidget(self.lang_combo)

        self.p_bar = QProgressBar()
        self.p_bar.setFormat("%p%")
        self.p_bar.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.p_bar)

        self.status_label = QLabel()
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #7f8c8d; font-weight: bold;")
        layout.addWidget(self.status_label)

        self.btn_start = QPushButton()
        self.btn_start.setObjectName("PrimaryBtn")
        self.btn_start.clicked.connect(self.start_processing)
        layout.addWidget(self.btn_start)

        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)
        layout.addWidget(self.log_output)

        self.footer = QLabel()
        self.footer.setOpenExternalLinks(True)
        self.footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.footer.setStyleSheet("font-size: 12px; color: #95a5a6;")
        layout.addWidget(self.footer)

        # UX: cursor de mano en controles interactivos.
        for widget in (self.btn_start, self.lang_combo, self.ui_lang_combo):
            widget.setCursor(Qt.CursorShape.PointingHandCursor)

        # UX: "Generar" solo se habilita cuando hay un video seleccionado.
        self.drop_zone.pathChanged.connect(self._update_start_enabled)
        self._update_start_enabled()

    def _update_start_enabled(self) -> None:
        if not self.is_processing:
            self.btn_start.setEnabled(bool(self.drop_zone.path()))

    # --- Internacionalización (i18n nativa de Qt) ---
    def _on_ui_language_changed(self) -> None:
        self._apply_ui_language(self.ui_lang_combo.currentData())

    def _apply_ui_language(self, code: str) -> None:
        """Instala/quita el QTranslator del idioma elegido."""
        app = QApplication.instance()
        if self._translator is not None:
            app.removeTranslator(self._translator)
            self._translator = None

        if code != "es":  # 'es' es el idioma fuente: no necesita .qm
            translator = QTranslator(self)
            if translator.load(str(_I18N_DIR / f"app_{code}.qm")):
                app.installTranslator(translator)
                self._translator = translator

        # installTranslator/removeTranslator disparan changeEvent(LanguageChange),
        # pero llamamos también por si el .qm no cargó.
        self._retranslate()

    def changeEvent(self, event: QEvent) -> None:
        if event.type() == QEvent.Type.LanguageChange:
            self._retranslate()
        super().changeEvent(event)

    def _retranslate(self) -> None:
        """Asigna todos los textos visibles según el idioma activo."""
        self.setWindowTitle("AutoClip")
        self.lbl_ui_lang.setText(self.tr("Idioma:"))
        video_label = self.tr("Video original:")
        self.lbl_video.setText(f"<b>{video_label}</b>")
        audio_label = self.tr("Idioma del audio:")
        self.lbl_audio.setText(f"<b>{audio_label}</b>")
        self.btn_start.setText(self.tr("GENERAR CLIPS"))
        developed_by = self.tr("Desarrollado por")
        self.footer.setText(
            f'{developed_by} '
            '<a href="https://github.com/fauregalliard" '
            'style="color:#445ade; text-decoration:none; font-weight:bold;">fauregalliard</a>'
        )
        if not self.is_processing:
            self.current_status_msg = self.tr("Listo para empezar")
            self.status_label.setText(self.current_status_msg)

        # Textos de la zona de arrastre (idle + título/filtro del diálogo).
        self.drop_zone.set_texts(
            self.tr("Arrastra un video aquí o haz clic para elegir"),
            self.tr("Seleccionar Video"),
            self.tr("Videos (*.mp4 *.mkv *.avi)"),
        )

        # Tooltips (también traducibles).
        self.btn_start.setToolTip(self.tr("Genera los clips verticales"))
        self.lang_combo.setToolTip(self.tr("Idioma hablado en el video"))
        self.ui_lang_combo.setToolTip(self.tr("Idioma de la aplicación"))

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
        path = self.drop_zone.path()
        if not path:
            return

        self.is_processing = True
        self.btn_start.setEnabled(False)
        self.drop_zone.setEnabled(False)
        self.lang_combo.setEnabled(False)
        self.log_output.clear()

        language = self.lang_combo.currentData()
        self.worker = GenerateClipsWorker(self._use_case, path, language)
        self.worker.progress.connect(self.update_status)
        self.worker.finished.connect(self.on_done)
        self.worker.start()

    def on_done(self, success: bool, msg: str) -> None:
        self.is_processing = False
        icon = "✅" if success else "⚠️"
        self.status_label.setText(f"{icon} {msg}")
        self.drop_zone.setEnabled(True)
        self.lang_combo.setEnabled(True)
        self._update_start_enabled()
        done_label = self.tr("Finalizado")
        self.log_output.append(f"\n{done_label}: {msg}")
