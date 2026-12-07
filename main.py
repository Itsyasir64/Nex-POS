"""NexPOS application entry point."""

import sys

from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow


def main() -> int:
    """Create the Qt application, apply styles, and open the main window."""
    app = QApplication(sys.argv)
    app.setApplicationName("NexPOS")
    app.setOrganizationName("NexPOS")

    try:
        from ui.styles import APP_STYLESHEET

        app.setStyleSheet(APP_STYLESHEET)
    except (ImportError, AttributeError):
        pass

    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
