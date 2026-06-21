"""Zona de arrastrar-y-soltar (o clic) para seleccionar el video."""
from __future__ import annotations

import os

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFileDialog, QFrame, QLabel, QVBoxLayout

_DEFAULT_EXTENSIONS = (".mp4", ".mkv", ".avi")


class DropZone(QFrame):
    """Contenedor donde el usuario suelta un video o hace clic para abrir el diálogo."""

    pathChanged = Signal(str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._path = ""
        self._idle_text = "Arrastra un video aquí o haz clic para elegir"
        self._dialog_title = "Seleccionar Video"
        self._dialog_filter = "Videos (*.mp4 *.mkv *.avi)"
        self._extensions = _DEFAULT_EXTENSIONS

        self.setObjectName("DropZone")
        self.setAcceptDrops(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setProperty("hasFile", False)
        self.setProperty("dragOver", False)

        self._label = QLabel(self._idle_text, self)
        self._label.setObjectName("DropZoneLabel")
        self._label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._label.setWordWrap(True)
        # Que los clics atraviesen la etiqueta hasta el contenedor.
        self._label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.addWidget(self._label)

        self._refresh()

    # --- API pública ---
    def path(self) -> str:
        return self._path

    def set_texts(self, idle_text: str, dialog_title: str, dialog_filter: str) -> None:
        """Asigna los textos (traducibles) gestionados por la ventana."""
        self._idle_text = idle_text
        self._dialog_title = dialog_title
        self._dialog_filter = dialog_filter
        self._refresh()

    # --- Estado / estilo ---
    def _refresh(self) -> None:
        if self._path:
            self._label.setText(f"🎬  {os.path.basename(self._path)}")
            self.setProperty("hasFile", True)
        else:
            self._label.setText(self._idle_text)
            self.setProperty("hasFile", False)
        self._restyle()

    def _restyle(self) -> None:
        # Reevalúa los selectores QSS basados en propiedades dinámicas.
        self.style().unpolish(self)
        self.style().polish(self)

    def _set_path(self, path: str) -> None:
        if path and path != self._path:
            self._path = path
            self._refresh()
            self.pathChanged.emit(path)

    def _is_valid(self, path: str) -> bool:
        return path.lower().endswith(self._extensions)

    # --- Clic para abrir el diálogo ---
    def mousePressEvent(self, event) -> None:
        if self.isEnabled() and event.button() == Qt.MouseButton.LeftButton:
            filename, _ = QFileDialog.getOpenFileName(
                self, self._dialog_title, "", self._dialog_filter
            )
            if filename:
                self._set_path(filename)
        super().mousePressEvent(event)

    # --- Arrastrar y soltar ---
    def dragEnterEvent(self, event) -> None:
        urls = event.mimeData().urls() if event.mimeData().hasUrls() else []
        if self.isEnabled() and any(self._is_valid(u.toLocalFile()) for u in urls):
            event.acceptProposedAction()
            self.setProperty("dragOver", True)
            self._restyle()
        else:
            event.ignore()

    def dragLeaveEvent(self, event) -> None:
        self.setProperty("dragOver", False)
        self._restyle()

    def dropEvent(self, event) -> None:
        self.setProperty("dragOver", False)
        self._restyle()
        for url in event.mimeData().urls():
            local = url.toLocalFile()
            if self._is_valid(local):
                self._set_path(local)
                event.acceptProposedAction()
                return
        event.ignore()
