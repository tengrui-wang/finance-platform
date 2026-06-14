from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget

from finance_platform.ui.widgets import format_number


class ModulePanel(QWidget):
    calculated = Signal(str, object, object, str, str, object, object)

    def __init__(self, title: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.title = title
        self.nav_title, self.nav_subtitle = self._split_title(title)
        self.root = QVBoxLayout(self)
        self.root.setContentsMargins(18, 16, 18, 18)
        self.root.setSpacing(12)

    def _split_title(self, title: str) -> tuple[str, str]:
        parts = title.split(" ", 1)
        return (parts[0], parts[1]) if len(parts) == 2 else (title, "")

    def add_hint(self, text: str) -> None:
        label = QLabel(text)
        label.setWordWrap(True)
        label.setObjectName("hintLabel")
        self.root.addWidget(label)

    def emit_result(
        self,
        inputs: dict,
        outputs: dict,
        formula: str,
        risk_note: str,
        figure=None,
        table_rows=None,
    ) -> None:
        self.calculated.emit(self.title, inputs, outputs, formula, risk_note, figure, table_rows or [])

    def calculate_current(self) -> None:
        if hasattr(self, "calculate"):
            self.calculate()
            return
        raise NotImplementedError(f"{self.title} 没有默认计算入口")

    def reset_fields(self) -> None:
        if not hasattr(self, "grid"):
            return
        for key, field in self.grid.fields.items():
            field.setText(self.grid.defaults.get(key, ""))


def result_lines(outputs: dict[str, float | str]) -> str:
    lines = []
    for key, value in outputs.items():
        if isinstance(value, float):
            lines.append(f"{key}: {format_number(value)}")
        else:
            lines.append(f"{key}: {value}")
    return "\n".join(lines)
