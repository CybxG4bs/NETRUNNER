"""Janela principal (esquelo da Fase). A UI nao executa comandos: so apresenta."""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QMainWindow, QVBoxLayout, QWidget

from netrunner import __version__
from netrunner.config.platform import PlatformInfo


class MainWindow(QMainWindow):
    def __init__(self, info: PlatformInfo) -> None:
        super().__init__()
        self.setWindowTitle(f"NETRUNNER {__version__}")
        self.resize(960, 600)

        title = QLabel("NETRUNNER")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle = QLabel("Wireless Security Audit Platform - Fase 2 (esqueleto)")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addStretch()
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addStretch()
        self.setCentralWidget(central)

        self.statusBar().showMessage(info.summary)