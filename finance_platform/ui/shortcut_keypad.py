from __future__ import annotations

from PySide6.QtWidgets import QApplication, QGridLayout, QHBoxLayout, QLineEdit, QPushButton, QSizePolicy, QVBoxLayout, QWidget

from finance_platform.ui.parameter_panel import BilingualLabel


class ShortcutKeypad(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("shortcutPanel")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 10)
        layout.setSpacing(18)
        layout.addLayout(self._numeric_keypad())
        layout.addLayout(self._variable_group("期权", "Option", ["S", "K", "T", "r", "σ", "q", "IV"]))
        layout.addLayout(self._variable_group("TVM", "Time Value", ["PV", "FV", "PMT", "N", "Rate"]))
        layout.addLayout(self._variable_group("现金流", "Cash Flow", ["NPV", "IRR"]))
        layout.addLayout(self._variable_group("债券", "Bond", ["YTM", "CAGR"]))
        layout.addStretch(1)

    def _numeric_keypad(self) -> QVBoxLayout:
        area = QVBoxLayout()
        area.setSpacing(9)
        title = BilingualLabel("数字键盘", "Numeric Keypad", compact=True)
        grid = QGridLayout()
        grid.setSpacing(6)
        rows = [
            ["7", "8", "9", "÷"],
            ["4", "5", "6", "×"],
            ["1", "2", "3", "−"],
            ["0", ".", "C", "+"],
            ["(", ")", "⌫", "="],
        ]
        for row, keys in enumerate(rows):
            for col, key in enumerate(keys):
                kind = "digitKey" if key in "0123456789." else "operatorKey"
                if key in {"C", "⌫"}:
                    kind = "actionKey"
                self._add_key(grid, key, row, col, kind)
        area.addWidget(title)
        area.addLayout(grid)
        return area

    def _variable_group(self, title: str, subtitle: str, keys: list[str]) -> QVBoxLayout:
        area = QVBoxLayout()
        area.setSpacing(9)
        heading = BilingualLabel(title, subtitle, compact=True)
        grid = QGridLayout()
        grid.setHorizontalSpacing(8)
        grid.setVerticalSpacing(8)
        for index, key in enumerate(keys):
            self._add_key(grid, key, index // 2, index % 2, "variableKey")
        area.addWidget(heading)
        area.addLayout(grid)
        area.addStretch(1)
        return area

    def _add_key(self, layout: QGridLayout, text: str, row: int, col: int, object_name: str) -> None:
        button = QPushButton(text)
        button.setObjectName(object_name)
        if object_name == "variableKey":
            button.setMinimumSize(64, 42)
            button.setSizePolicy(QSizePolicy.MinimumExpanding, QSizePolicy.Fixed)
        else:
            button.setFixedSize(48, 32)
            button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        button.clicked.connect(lambda checked=False, value=text: self.insert_text(value))
        layout.addWidget(button, row, col)

    def insert_text(self, text: str) -> None:
        widget = QApplication.focusWidget()
        if not isinstance(widget, QLineEdit):
            return
        replacements = {"÷": "/", "×": "*", "−": "-", "=": ""}
        if text == "C":
            widget.clear()
        elif text == "⌫":
            widget.backspace()
        else:
            widget.insert(replacements.get(text, text))
