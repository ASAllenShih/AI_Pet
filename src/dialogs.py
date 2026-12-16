"""Shared helpers for application-modal dialogs above the always-on-top pet."""

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import QApplication, QMessageBox


def show_topmost_message(parent, title, text, icon):
    """Show a modal message box above the desktop pet and other app windows."""
    box = QMessageBox(None)
    box.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
    box.setWindowModality(Qt.WindowModality.ApplicationModal)
    box.setIcon(icon)
    box.setWindowTitle(title)
    box.setText(text)
    box.adjustSize()

    screen = None
    if parent is not None and hasattr(parent, "screen"):
        screen = parent.screen()
    if screen is None:
        screen = QApplication.primaryScreen()
    geometry = (
        screen.availableGeometry()
        if hasattr(screen, "availableGeometry")
        else screen.geometry()
    )
    box.move(geometry.center() - box.rect().center())

    def _bring_to_front():
        if hasattr(box, "raise_"):
            box.raise_()
        if hasattr(box, "activateWindow"):
            box.activateWindow()

    QTimer.singleShot(0, _bring_to_front)
    return box.exec()
