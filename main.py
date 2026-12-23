"""Main Application."""

import sys

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont

from src.gui.main_window import MainWindow


def main() -> None:
    """Launch the app."""
    app = QApplication(sys.argv)

    app_font = QFont()
    app_font.setFamilies([
        "Book Antiqua",
        "Palatino Linotype",
        "Georgia",
        "Serif"
    ])
    app_font.setPointSize(10)
    app.setFont(app_font)

    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
