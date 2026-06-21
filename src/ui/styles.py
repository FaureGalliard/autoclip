"""Hoja de estilos QSS de la aplicación."""

STYLE_SHEET = """
    QMainWindow { background-color: #f4f6f9; }
    QWidget { font-family: 'Segoe UI', system-ui, sans-serif; color: #2c3e50; }
    QLabel#Title { color: #2c3e50; font-size: 28px; font-weight: 800; margin-bottom: 5px; }
    QLabel#Subtitle { color: #7f8c8d; font-size: 14px; margin-bottom: 15px; }
    QLineEdit { border: 2px solid #dcdde1; border-radius: 8px; padding: 10px; background-color: #ffffff; font-size: 13px;}
    QLineEdit:hover { border: 2px solid #c4c9d4; }
    QLineEdit:focus { border: 2px solid #445ade; }

    QPushButton { background-color: #2c3e50; color: white; border-radius: 8px; padding: 10px 20px; font-weight: bold; font-size: 13px;}
    QPushButton:hover { background-color: #34495e; }
    QPushButton:pressed { background-color: #22303d; }
    QPushButton:focus { outline: none; border: 2px solid #6b82ff; }
    QPushButton:disabled { background-color: #bdc3c7; color: #7f8c8d; }
    QPushButton#PrimaryBtn { background-color: #445ade; font-size: 14px; padding: 12px;}
    QPushButton#PrimaryBtn:hover { background-color: #3548b1; }
    QPushButton#PrimaryBtn:pressed { background-color: #2c3c99; }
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
        font-size: 10pt;  /* en pt (no px): evita pointSize=-1 y el warning de QFont en el popup nativo */
        min-height: 20px;
    }
    QComboBox:hover { border: 2px solid #c4c9d4; }
    QComboBox:focus { border: 2px solid #445ade; }
    QComboBox:disabled { background-color: #f0f1f4; color: #a0a5ad; }
    
    QComboBox::drop-down { 
        border: none; 
        width: 30px; 
    }
    
    /* Deja que Qt maneje la flecha por defecto eliminando el hack de bordes, 
       o usa una imagen (image: url(...)) */
    QComboBox::down-arrow {
        /* image: url(flecha.png); Descomenta si usas una imagen propia */
    }

    QComboBox QAbstractItemView {
        border: 1px solid #dcdde1;
        background-color: #ffffff;
        color: #2c3e50;
        selection-background-color: #445ade;
        selection-color: #ffffff;
        outline: none;
        /* ELIMINADO: padding: 4px; */
        /* ELIMINADO: border-radius: 6px; (Suele dar problemas visuales en las esquinas de los popups) */
    }
    
    QComboBox QAbstractItemView::item {
        min-height: 26px;
        padding: 4px 10px; /* Maneja el espacio interno aquí */
    }
    
    QComboBox QAbstractItemView::item:hover {
        background-color: #eef1ff;
        color: #2c3e50;
    }

    QToolTip {
        background-color: #2c3e50;
        color: #ffffff;
        border: none;
        border-radius: 4px;
        padding: 5px 8px;
        font-size: 12px;
    }

    QFrame#DropZone {
        border: 2px dashed #c4c9d4;
        border-radius: 12px;
        background-color: #ffffff;
        min-height: 80px;
    }
    QFrame#DropZone:hover {
        border-color: #445ade;
        background-color: #f7f9ff;
    }
    QFrame#DropZone[dragOver="true"] {
        border-color: #445ade;
        background-color: #eef1ff;
    }
    QFrame#DropZone[hasFile="true"] {
        border-style: solid;
        border-color: #445ade;
        background-color: #f7f9ff;
    }
    QLabel#DropZoneLabel {
        color: #7f8c8d;
        font-size: 10pt;
        background: transparent;
        border: none;
    }
    QFrame#DropZone[hasFile="true"] QLabel#DropZoneLabel {
        color: #2c3e50;
        font-weight: bold;
    }
"""
