import sys
import os

# Agregamos la ruta actual al path para asegurar importaciones correctas
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from PyQt6.QtWidgets import QApplication
from ui.main_window_qt import MainWindowQt

if __name__ == "__main__":
    try:
        app = QApplication(sys.argv)
        window = MainWindowQt()
        window.show()
        sys.exit(app.exec())
    except Exception as e:
        print(f"Error iniciando la aplicación: {e}")