from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QWidget

from finance_platform.ui.parameter_panel import PrimaryActionButton


class TopCommandBar(QWidget):
    calculateClicked = Signal()
    resetClicked = Signal()
    importClicked = Signal()
    exportClicked = Signal()
    settingsClicked = Signal()

    def __init__(self, app_name: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("topCommandBar")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(16, 10, 16, 10)
        layout.setSpacing(10)
        self.app_label = QLabel(app_name)
        self.app_label.setObjectName("appTitle")
        self.module_label = QLabel("")
        self.module_label.setObjectName("currentModule")
        self.calculate_button = PrimaryActionButton("计算  Calculate")
        self.calculate_button.setToolTip("执行当前模块计算。快捷键：Ctrl+Enter 或 F5")
        self.reset_button = QPushButton("重置 Reset")
        self.import_button = QPushButton("导入 Import")
        self.export_button = QPushButton("导出 Export")
        self.settings_button = QPushButton("设置 Settings")
        self.calculate_button.clicked.connect(self.calculateClicked)
        self.reset_button.clicked.connect(self.resetClicked)
        self.import_button.clicked.connect(self.importClicked)
        self.export_button.clicked.connect(self.exportClicked)
        self.settings_button.clicked.connect(self.settingsClicked)
        layout.addWidget(self.app_label)
        layout.addWidget(self.module_label)
        layout.addStretch(1)
        layout.addWidget(self.reset_button)
        layout.addWidget(self.import_button)
        layout.addWidget(self.export_button)
        layout.addWidget(self.settings_button)
        layout.addWidget(self.calculate_button)

    def set_module(self, title: str, subtitle: str) -> None:
        self.module_label.setText(f"{title}  ·  {subtitle}")
