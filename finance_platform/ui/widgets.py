from __future__ import annotations

from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTableWidget, QTableWidgetItem

from finance_platform.ui.parameter_panel import (
    BilingualLabel,
    Card,
    CollapsiblePanel,
    FieldGrid,
    ParameterField,
    PrimaryActionButton,
    format_number,
    parse_float,
)
from finance_platform.ui.shortcut_keypad import ShortcutKeypad as ShortcutPanel


def fill_table(table: QTableWidget, rows: list[dict[str, Any]], columns: list[tuple[str, str]]) -> None:
    table.setColumnCount(len(columns))
    table.setHorizontalHeaderLabels([label for _, label in columns])
    table.setRowCount(len(rows))
    for r, row in enumerate(rows):
        for c, (key, _) in enumerate(columns):
            value = row.get(key, "")
            text = format_number(value, 4) if isinstance(value, float) else str(value)
            item = QTableWidgetItem(text)
            item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            table.setItem(r, c, item)
    table.resizeColumnsToContents()
