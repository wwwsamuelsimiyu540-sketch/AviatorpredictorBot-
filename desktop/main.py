import sys
from PySide6.QtWidgets import QApplication
from desktop.ui import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("SAEM TECH MOBILE")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
