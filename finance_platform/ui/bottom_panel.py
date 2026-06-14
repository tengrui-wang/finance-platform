from __future__ import annotations

import json
from typing import Any

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QDockWidget, QLabel, QPushButton, QTableWidget, QTableWidgetItem, QTabWidget, QVBoxLayout, QWidget

from finance_platform.charts.plotters import create_figure
from finance_platform.ui.widgets import fill_table


class BottomPanel(QDockWidget):
    maximizeRequested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__("图表 / 历史记录 / 数据表", parent)
        self.setObjectName("bottomPanel")
        self.setAllowedAreas(Qt.BottomDockWidgetArea)
        self.setFeatures(QDockWidget.DockWidgetClosable | QDockWidget.DockWidgetMovable | QDockWidget.DockWidgetFloatable)
        self.tabs = QTabWidget()
        self.chart_page = QWidget()
        self.chart_layout = QVBoxLayout(self.chart_page)
        self.chart_layout.setContentsMargins(12, 12, 12, 12)
        self.empty_chart = QLabel("暂无图表，请先点击计算\nNo chart yet. Click Calculate first.")
        self.empty_chart.setObjectName("emptyState")
        self.empty_chart.setAlignment(Qt.AlignCenter)
        self.figure_canvas = FigureCanvasQTAgg(create_figure())
        self.figure_canvas.setVisible(False)
        self.chart_layout.addWidget(self.empty_chart, 1)
        self.chart_layout.addWidget(self.figure_canvas, 1)
        self.history_table = QTableWidget(0, 4)
        self.history_table.setHorizontalHeaderLabels(["时间", "模块", "输入", "输出"])
        self.data_table = QTableWidget(0, 0)
        self.tabs.addTab(self.chart_page, "图表 Chart")
        self.tabs.addTab(self.history_table, "历史 History")
        self.tabs.addTab(self.data_table, "数据 Data")
        self.setWidget(self.tabs)

    def set_figure(self, figure: Any) -> None:
        self.figure_canvas.setParent(None)
        self.figure_canvas = FigureCanvasQTAgg(figure)
        self.empty_chart.setVisible(False)
        self.figure_canvas.setVisible(True)
        self.chart_layout.addWidget(self.figure_canvas, 1)
        self.figure_canvas.draw()
        self.tabs.setCurrentIndex(0)

    def set_data_rows(self, rows: list[dict]) -> None:
        if rows:
            fill_table(self.data_table, rows, [(key, key) for key in rows[0].keys()])
            self.tabs.setCurrentIndex(2)

    def set_history_rows(self, rows: list[dict]) -> None:
        self.history_table.setRowCount(len(rows))
        for r, row in enumerate(rows):
            values = [
                row["created_at"],
                row["module"],
                json.dumps(row["inputs"], ensure_ascii=False),
                json.dumps(row["outputs"], ensure_ascii=False),
            ]
            for c, value in enumerate(values):
                self.history_table.setItem(r, c, QTableWidgetItem(value))
        self.history_table.resizeColumnsToContents()


class BottomRestoreButton(QPushButton):
    def __init__(self, parent=None) -> None:
        super().__init__("显示底部面板  Show Bottom Panel", parent)
        self.setObjectName("statusButton")
        self.setVisible(False)
