"""Hoja de estilos QSS de la aplicación."""

STYLE_SHEET = """
    QMainWindow { background-color: #f4f6f9; }
    QWidget { font-family: 'Segoe UI', system-ui, sans-serif; color: #2c3e50; }
    QLabel#Title { color: #2c3e50; font-size: 28px; font-weight: 800; margin-bottom: 5px; }
    QLabel#Subtitle { color: #7f8c8d; font-size: 14px; margin-bottom: 15px; }
    QLineEdit { border: 2px solid #dcdde1; border-radius: 8px; padding: 10px; background-color: #ffffff; font-size: 13px;}
    QLineEdit:focus { border: 2px solid #445ade; }
    QPushButton { background-color: #2c3e50; color: white; border-radius: 8px; padding: 10px 20px; font-weight: bold; font-size: 13px;}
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

    QComboBox {
        border: 2px solid #dcdde1;
        border-radius: 8px;
        padding: 6px 10px;
        background-color: #ffffff;
        color: #2c3e50;
        font-size: 13px;
        min-height: 20px;
    }
    QComboBox:hover { border: 2px solid #445ade; }
    QComboBox:disabled { background-color: #f0f1f4; color: #a0a5ad; }
    QComboBox::drop-down { border: none; width: 24px; }
    QComboBox::down-arrow {
        image: none;
        border-left: 5px solid transparent;
        border-right: 5px solid transparent;
        border-top: 6px solid #7f8c8d;
        margin-right: 8px;
    }
    QComboBox QAbstractItemView {
        border: 1px solid #dcdde1;
        background-color: #ffffff;
        color: #2c3e50;
        selection-background-color: #445ade;
        selection-color: #ffffff;
        outline: none;
    }
"""
