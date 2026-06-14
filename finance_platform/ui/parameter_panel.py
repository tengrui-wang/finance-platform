from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QToolButton,
    QVBoxLayout,
    QWidget,
)


def parse_float(text: str) -> float:
    value = text.strip().replace(",", "")
    if value.endswith("%"):
        return float(value[:-1]) / 100.0
    return float(value)


def format_number(value: float, digits: int = 6) -> str:
    if abs(value) >= 1000:
        return f"{value:,.{digits}f}".rstrip("0").rstrip(".")
    return f"{value:.{digits}f}".rstrip("0").rstrip(".")


@dataclass(frozen=True)
class LabelParts:
    primary: str
    secondary: str


def split_bilingual_text(text: str) -> LabelParts:
    cleaned = text.strip()
    for separator in [" / ", "/", " · "]:
        if separator in cleaned:
            left, right = cleaned.split(separator, 1)
            return LabelParts(left.strip(), right.strip())
    parts = cleaned.split(" ", 1)
    if len(parts) == 2 and any(ch.isascii() and ch.isalpha() for ch in parts[1]):
        return LabelParts(parts[0].strip(), parts[1].strip())
    return LabelParts(cleaned, "")


class BilingualLabel(QWidget):
    def __init__(self, primary: str, secondary: str = "", parent: QWidget | None = None, compact: bool = False) -> None:
        super().__init__(parent)
        self.setObjectName("compactBilingualLabel" if compact else "bilingualLabel")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2 if compact else 1)
        self.primary = QLabel(primary, self)
        self.primary.setObjectName("compactBilingualPrimary" if compact else "bilingualPrimary")
        self.secondary = QLabel(secondary, self)
        self.secondary.setObjectName("compactBilingualSecondary" if compact else "bilingualSecondary")
        layout.addWidget(self.primary)
        layout.addWidget(self.secondary)
        self.secondary.setVisible(bool(secondary))

    @classmethod
    def from_text(cls, text: str, compact: bool = False) -> "BilingualLabel":
        parts = split_bilingual_text(text)
        return cls(parts.primary, parts.secondary, compact=compact)


class Card(QFrame):
    def __init__(self, title: str = "", subtitle: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("card")
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(14, 12, 14, 14)
        self.layout.setSpacing(8)
        if title:
            self.layout.addWidget(BilingualLabel(title, subtitle))


class ParameterField(QWidget):
    def __init__(
        self,
        primary: str,
        secondary: str,
        default: float | str,
        unit: str,
        tooltip: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("parameterField")
        self.setToolTip(tooltip)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(5)
        layout.addWidget(BilingualLabel(primary, secondary))
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)
        self.edit = QLineEdit(str(default))
        self.edit.setToolTip(tooltip)
        self.edit.setPlaceholderText(secondary or primary)
        self.unit_label = QLabel(unit)
        self.unit_label.setObjectName("unitLabel")
        self.unit_label.setWordWrap(True)
        row.addWidget(self.edit, 1)
        layout.addLayout(row)
        layout.addWidget(self.unit_label)

    def value(self) -> float:
        return parse_float(self.edit.text())


class FieldGrid:
    def __init__(self, layout: QGridLayout) -> None:
        self.layout = layout
        self.fields: dict[str, QLineEdit] = {}
        self.parameter_fields: dict[str, ParameterField] = {}
        self.defaults: dict[str, str] = {}
        self.combos: dict[str, Any] = {}
        self.layout.setHorizontalSpacing(16)
        self.layout.setVerticalSpacing(12)

    def add_number(self, key: str, label: str, default: float | str, unit: str, tip: str, row: int, col: int) -> QLineEdit:
        parts = split_bilingual_text(label)
        field = ParameterField(parts.primary, parts.secondary, default, unit, tip)
        self.layout.addWidget(field, row, col)
        self.layout.setColumnStretch(col, 1)
        self.fields[key] = field.edit
        self.parameter_fields[key] = field
        self.defaults[key] = str(default)
        return field.edit

    def values(self) -> dict[str, float]:
        return {key: parse_float(field.text()) for key, field in self.fields.items()}


class PrimaryActionButton(QPushButton):
    def __init__(self, text: str, parent: QWidget | None = None) -> None:
        super().__init__(text, parent)
        self.setObjectName("primaryActionButton")
        self.setCursor(Qt.PointingHandCursor)


class CollapsiblePanel(Card):
    def __init__(self, title: str, subtitle: str = "", expanded: bool = True, parent: QWidget | None = None) -> None:
        super().__init__(parent=parent)
        self.header = QToolButton()
        self.header.setObjectName("collapsibleHeader")
        self.header.setText(f"{title}\n{subtitle}" if subtitle else title)
        self.header.setCheckable(True)
        self.header.setChecked(expanded)
        self.header.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.header.toggled.connect(self._set_expanded)
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(0, 6, 0, 0)
        self.content_layout.setSpacing(8)
        self.layout.addWidget(self.header)
        self.layout.addWidget(self.content)
        self._set_expanded(expanded)

    def _set_expanded(self, expanded: bool) -> None:
        self.header.setArrowType(Qt.DownArrow if expanded else Qt.RightArrow)
        self.content.setVisible(expanded)
