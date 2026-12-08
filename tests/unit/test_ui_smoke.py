import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

def test_main_window_builds():
    pytest.importorskip("PySide6")
    from PySide6.QtWidgets import QApplication

    from netrunner.config.platform import detect_platform
    from netrunner.ui.main_window import MainWindow

    app = QApplication.instance() or QApplication([])
    window = MainWindow(detect_platform())
    assert "NETRUNNER" in window.windowTitle()
    assert window.statusBar().currentMessage()
    window.close()
    assert app is not None