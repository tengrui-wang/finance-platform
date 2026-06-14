from __future__ import annotations

from dataclasses import dataclass

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtWidgets import QLabel, QListWidget, QListWidgetItem, QVBoxLayout, QWidget


@dataclass(frozen=True)
class NavItem:
    title: str
    subtitle: str


class SidebarItem(QWidget):
    def __init__(self, title: str, subtitle: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("sidebarItem")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setMinimumHeight(58)
        self.setStyleSheet("QWidget#sidebarItem { background: transparent; border-radius: 8px; }")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 7, 12, 7)
        layout.setSpacing(3)
        self.title_label = QLabel(title)
        self.title_label.setObjectName("navTitle")
        self.title_label.setMinimumHeight(21)
        self.title_label.setStyleSheet(
            "QLabel#navTitle { background: transparent; color: #f8fafc; "
            "font-size: 15px; font-weight: 750; border: none; padding: 0; }"
        )
        self.subtitle_label = QLabel(subtitle)
        self.subtitle_label.setObjectName("navSubtitle")
        self.subtitle_label.setMinimumHeight(16)
        self.subtitle_label.setStyleSheet(
            "QLabel#navSubtitle { background: transparent; color: #aab4c5; "
            "font-size: 11px; border: none; padding: 0; }"
        )
        layout.addWidget(self.title_label)
        layout.addWidget(self.subtitle_label)

    def set_active(self, active: bool) -> None:
        background = "#1d4ed8" if active else "transparent"
        title_color = "#ffffff" if active else "#f8fafc"
        subtitle_color = "#dbeafe" if active else "#aab4c5"
        self.setStyleSheet(f"QWidget#sidebarItem {{ background: {background}; border-radius: 8px; }}")
        self.title_label.setStyleSheet(
            "QLabel#navTitle { background: transparent; "
            f"color: {title_color}; font-size: 15px; font-weight: 750; border: none; padding: 0; }}"
        )
        self.subtitle_label.setStyleSheet(
            "QLabel#navSubtitle { background: transparent; "
            f"color: {subtitle_color}; font-size: 11px; border: none; padding: 0; }}"
        )


class Sidebar(QListWidget):
    moduleChanged = Signal(int)

    def __init__(self, items: list[NavItem], parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("sidebar")
        self.setFixedWidth(210)
        self._widgets: list[SidebarItem] = []
        for item in items:
            row = QListWidgetItem()
            row.setSizeHint(QSize(190, 62))
            self.addItem(row)
            widget = SidebarItem(item.title, item.subtitle)
            self._widgets.append(widget)
            self.setItemWidget(row, widget)
        self.currentRowChanged.connect(self.moduleChanged)
        self.currentRowChanged.connect(self._sync_active_item)
        self.setCurrentRow(0)
        self._sync_active_item(0)

    def _sync_active_item(self, index: int) -> None:
        for row, widget in enumerate(self._widgets):
            widget.set_active(row == index)
