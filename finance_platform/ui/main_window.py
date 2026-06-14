from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QKeySequence
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSplitter,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from finance_platform import __app_name__
from finance_platform.storage.db import Database
from finance_platform.ui.bottom_panel import BottomPanel, BottomRestoreButton
from finance_platform.ui.modules.bond_panel import BondPanel
from finance_platform.ui.modules.cashflow_panel import CashFlowPanel
from finance_platform.ui.modules.financial_panel import FinancialPanel
from finance_platform.ui.modules.loan_panel import LoanPanel
from finance_platform.ui.modules.misc_panel import MiscPanel
from finance_platform.ui.modules.option_panel import OptionPanel
from finance_platform.ui.modules.strategy_panel import StrategyPanel
from finance_platform.ui.result_panel import ResultPanel
from finance_platform.ui.shortcut_keypad import ShortcutKeypad
from finance_platform.ui.sidebar import NavItem, Sidebar
from finance_platform.ui.top_command_bar import TopCommandBar


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(__app_name__)
        self.resize(1440, 900)
        self.db = Database()
        self.last_outputs: dict[str, Any] = {}
        self.last_inputs: dict[str, Any] = {}
        self.last_module = ""
        self.last_figure = None
        self.shortcut_panel_hidden = False
        self.bottom_maximized = False
        self._build_actions()
        self._build_ui()
        self._load_style()
        self.refresh_history()

    def _build_actions(self) -> None:
        menu = self.menuBar()
        file_menu = menu.addMenu("文件")
        view_menu = menu.addMenu("视图")

        self.calculate_action = QAction("计算 Calculate", self)
        self.calculate_action.setShortcut(QKeySequence("Ctrl+Return"))
        self.calculate_action.triggered.connect(self.calculate_current)
        self.calculate_enter_action = QAction("计算 Calculate Ctrl+Enter", self)
        self.calculate_enter_action.setShortcut(QKeySequence("Ctrl+Enter"))
        self.calculate_enter_action.triggered.connect(self.calculate_current)
        self.calculate_f5_action = QAction("计算 Calculate F5", self)
        self.calculate_f5_action.setShortcut(QKeySequence("F5"))
        self.calculate_f5_action.triggered.connect(self.calculate_current)
        self.addAction(self.calculate_action)
        self.addAction(self.calculate_enter_action)
        self.addAction(self.calculate_f5_action)

        import_action = QAction("导入 Import", self)
        import_action.triggered.connect(self.import_params)
        export_action = QAction("导出 Export", self)
        export_action.triggered.connect(self.export_results)
        chart_action = QAction("导出图表 Export Chart", self)
        chart_action.triggered.connect(self.export_chart)
        quit_action = QAction("退出 Exit", self)
        quit_action.triggered.connect(QApplication.quit)

        self.toggle_bottom_action = QAction("显示/隐藏底部面板 Toggle Bottom Panel", self)
        self.toggle_bottom_action.setShortcut(QKeySequence("Ctrl+J"))
        self.toggle_bottom_action.triggered.connect(self.toggle_bottom_dock)
        self.toggle_shortcut_action = QAction("显示/隐藏快捷键面板 Toggle Shortcut Panel", self)
        self.toggle_shortcut_action.setShortcut(QKeySequence("Ctrl+K"))
        self.toggle_shortcut_action.triggered.connect(self.toggle_shortcut_panel)
        self.maximize_bottom_action = QAction("最大化/还原底部面板 Maximize Bottom Panel", self)
        self.maximize_bottom_action.setShortcut(QKeySequence("Ctrl+Shift+J"))
        self.maximize_bottom_action.triggered.connect(self.toggle_bottom_maximize)

        file_menu.addActions([import_action, export_action, chart_action])
        file_menu.addSeparator()
        file_menu.addAction(quit_action)
        view_menu.addActions([self.toggle_bottom_action, self.maximize_bottom_action, self.toggle_shortcut_action])

    def _build_ui(self) -> None:
        panels = [OptionPanel(), FinancialPanel(), LoanPanel(), CashFlowPanel(), BondPanel(), StrategyPanel(), MiscPanel()]
        self.stack = QStackedWidget()
        for panel in panels:
            panel.calculated.connect(self.handle_calculated)
            self.stack.addWidget(panel)

        self.top_bar = TopCommandBar(__app_name__)
        self.top_bar.calculateClicked.connect(self.calculate_current)
        self.top_bar.resetClicked.connect(self.reset_current)
        self.top_bar.importClicked.connect(self.import_params)
        self.top_bar.exportClicked.connect(self.export_results)
        self.top_bar.settingsClicked.connect(self.show_settings)

        nav_items = [NavItem(panel.nav_title, panel.nav_subtitle) for panel in panels]
        self.sidebar = Sidebar(nav_items)
        self.sidebar.moduleChanged.connect(self.change_module)

        self.result_panel = ResultPanel()
        self.result_panel.setMinimumWidth(370)

        center = self._build_center_panel()
        work_splitter = QSplitter(Qt.Horizontal)
        work_splitter.addWidget(self.sidebar)
        work_splitter.addWidget(center)
        work_splitter.addWidget(self.result_panel)
        work_splitter.setSizes([210, 830, 400])

        root = QWidget()
        root_layout = QVBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)
        root_layout.addWidget(self.top_bar)
        root_layout.addWidget(work_splitter, 1)
        self.setCentralWidget(root)

        self.bottom_panel = BottomPanel(self)
        self.bottom_panel.visibilityChanged.connect(self._sync_bottom_restore_button)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.bottom_panel)
        self.bottom_panel.resize(self.width(), 260)
        self.bottom_restore_button = BottomRestoreButton()
        self.bottom_restore_button.clicked.connect(lambda: self.bottom_panel.setVisible(True))
        self.statusBar().addPermanentWidget(self.bottom_restore_button)
        self.statusBar().showMessage("就绪 Ready")
        self.change_module(0)

    def _build_center_panel(self) -> QWidget:
        center = QWidget()
        center_layout = QVBoxLayout(center)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)

        self.center_splitter = QSplitter(Qt.Vertical)
        self.center_splitter.setChildrenCollapsible(True)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(self.stack)
        self.center_splitter.addWidget(scroll)

        self.shortcut_panel_container = QFrame()
        self.shortcut_panel_container.setObjectName("shortcutContainer")
        shortcut_layout = QVBoxLayout(self.shortcut_panel_container)
        shortcut_layout.setContentsMargins(12, 8, 12, 12)
        shortcut_layout.setSpacing(8)
        header = QHBoxLayout()
        title = QPushButton("隐藏快捷键面板  Hide Shortcuts")
        title.setObjectName("secondaryButton")
        title.clicked.connect(self.toggle_shortcut_panel)
        header.addWidget(title)
        header.addStretch(1)
        shortcut_layout.addLayout(header)
        shortcut_layout.addWidget(ShortcutKeypad())
        self.center_splitter.addWidget(self.shortcut_panel_container)
        self.center_splitter.setSizes([640, 220])
        center_layout.addWidget(self.center_splitter, 1)

        self.shortcut_restore_bar = QFrame()
        self.shortcut_restore_bar.setObjectName("shortcutRestoreBar")
        restore_layout = QHBoxLayout(self.shortcut_restore_bar)
        restore_layout.setContentsMargins(12, 7, 12, 7)
        self.show_shortcut_button = QPushButton("显示快捷键面板  Show Shortcut Keypad")
        self.show_shortcut_button.setObjectName("secondaryButton")
        self.show_shortcut_button.clicked.connect(self.toggle_shortcut_panel)
        restore_layout.addWidget(self.show_shortcut_button)
        restore_layout.addStretch(1)
        self.shortcut_restore_bar.setVisible(False)
        center_layout.addWidget(self.shortcut_restore_bar)
        return center

    def change_module(self, index: int) -> None:
        if index < 0:
            return
        self.stack.setCurrentIndex(index)
        panel = self.stack.currentWidget()
        self.top_bar.set_module(panel.nav_title, panel.nav_subtitle)
        self.statusBar().showMessage(f"当前模块：{panel.nav_title}  {panel.nav_subtitle}", 2500)

    def calculate_current(self) -> None:
        panel = self.stack.currentWidget()
        try:
            panel.calculate_current()
            self.statusBar().showMessage("计算完成 Calculation complete", 3500)
        except Exception as exc:
            self.statusBar().showMessage("参数错误 Parameter error", 3500)
            QMessageBox.warning(self, "参数错误 Parameter Error", str(exc))

    def reset_current(self) -> None:
        panel = self.stack.currentWidget()
        if hasattr(panel, "reset_fields"):
            panel.reset_fields()
        self.statusBar().showMessage("已重置当前模块 Reset current module", 2500)

    def show_settings(self) -> None:
        QMessageBox.information(self, "设置 Settings", "设置面板将在后续版本开放。\nSettings will be available in a later version.")

    def handle_calculated(self, module: str, inputs: dict, outputs: dict, formula: str, risk: str, figure: Any, table_rows: list[dict]) -> None:
        self.last_module = module
        self.last_inputs = inputs
        self.last_outputs = outputs
        self.last_figure = figure
        self.db.add_history(module, inputs, outputs, formula, risk)
        self.result_panel.update_result(outputs, formula, risk)
        if figure is not None:
            self.bottom_panel.set_figure(figure)
        if table_rows:
            self.bottom_panel.set_data_rows(table_rows)
        self.refresh_history()

    def refresh_history(self) -> None:
        self.bottom_panel.set_history_rows(self.db.list_history(200))

    def toggle_bottom_dock(self) -> None:
        self.bottom_panel.setVisible(not self.bottom_panel.isVisible())

    def toggle_bottom_maximize(self) -> None:
        if not self.bottom_panel.isVisible():
            self.bottom_panel.setVisible(True)
        self.bottom_maximized = not self.bottom_maximized
        if self.bottom_maximized:
            self.bottom_panel.setMinimumHeight(max(420, self.height() - 180))
            self.statusBar().showMessage("底部面板已最大化 Bottom panel maximized", 2500)
        else:
            self.bottom_panel.setMinimumHeight(160)
            self.bottom_panel.resize(self.width(), 260)
            self.statusBar().showMessage("底部面板已还原 Bottom panel restored", 2500)

    def _sync_bottom_restore_button(self, visible: bool) -> None:
        self.bottom_restore_button.setVisible(not visible)

    def toggle_shortcut_panel(self) -> None:
        sizes = self.center_splitter.sizes()
        if not self.shortcut_panel_hidden:
            self._last_shortcut_height = sizes[1] if len(sizes) > 1 else 220
            self.shortcut_panel_container.setVisible(False)
            self.shortcut_restore_bar.setVisible(True)
            self.shortcut_panel_hidden = True
            self.center_splitter.setSizes([sum(sizes), 0])
        else:
            height = getattr(self, "_last_shortcut_height", 220)
            self.shortcut_panel_container.setVisible(True)
            self.shortcut_restore_bar.setVisible(False)
            self.shortcut_panel_hidden = False
            total = max(sum(sizes), 780)
            self.center_splitter.setSizes([max(total - height, 460), height])

    def import_params(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "导入参数 Import Parameters", "", "Data Files (*.csv *.xlsx *.json);;All Files (*)")
        if not path:
            return
        try:
            params = self._read_params(Path(path))
            panel = self.stack.currentWidget()
            if hasattr(panel, "grid"):
                fields = panel.grid.fields
                for key, value in params.items():
                    if key in fields:
                        fields[key].setText(str(value))
            self.statusBar().showMessage("参数已导入 Parameters imported", 2500)
        except Exception as exc:
            QMessageBox.warning(self, "导入失败 Import Failed", str(exc))

    def _read_params(self, path: Path) -> dict[str, Any]:
        if path.suffix.lower() == ".json":
            return json.loads(path.read_text(encoding="utf-8"))
        if path.suffix.lower() == ".csv":
            with path.open("r", newline="", encoding="utf-8-sig") as fh:
                reader = csv.reader(fh)
                return {row[0]: row[1] for row in reader if len(row) >= 2}
        if path.suffix.lower() in {".xlsx", ".xls"}:
            import pandas as pd

            df = pd.read_excel(path)
            return {str(row.iloc[0]): row.iloc[1] for _, row in df.iterrows()}
        raise ValueError("不支持的文件格式 Unsupported file format")

    def export_results(self) -> None:
        if not self.last_outputs:
            QMessageBox.information(self, "没有结果 No Results", "请先执行一次计算\nRun a calculation first")
            return
        path, _ = QFileDialog.getSaveFileName(self, "导出结果 Export Results", "results.csv", "CSV (*.csv);;Excel (*.xlsx);;JSON (*.json)")
        if not path:
            return
        try:
            payload = {"module": self.last_module, "inputs": self.last_inputs, "outputs": self.last_outputs}
            suffix = Path(path).suffix.lower()
            if suffix == ".json":
                Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            elif suffix == ".xlsx":
                import pandas as pd

                rows = [{"type": "input", "key": k, "value": v} for k, v in self.last_inputs.items()]
                rows.extend({"type": "output", "key": k, "value": v} for k, v in self.last_outputs.items())
                pd.DataFrame(rows).to_excel(path, index=False)
            else:
                with Path(path).open("w", newline="", encoding="utf-8-sig") as fh:
                    writer = csv.writer(fh)
                    writer.writerow(["type", "key", "value"])
                    for key, value in self.last_inputs.items():
                        writer.writerow(["input", key, value])
                    for key, value in self.last_outputs.items():
                        writer.writerow(["output", key, value])
            self.statusBar().showMessage("结果已导出 Results exported", 2500)
        except Exception as exc:
            QMessageBox.warning(self, "导出失败 Export Failed", str(exc))

    def export_chart(self) -> None:
        if self.last_figure is None:
            QMessageBox.information(self, "没有图表 No Chart", "请先执行带图表的计算\nRun a chart calculation first")
            return
        path, _ = QFileDialog.getSaveFileName(self, "导出图表 Export Chart", "chart.png", "PNG (*.png);;PDF (*.pdf);;SVG (*.svg)")
        if path:
            self.last_figure.savefig(path, dpi=180)
            self.statusBar().showMessage("图表已导出 Chart exported", 2500)

    def _load_style(self) -> None:
        qss_path = Path(__file__).with_name("styles.qss")
        self.setStyleSheet(qss_path.read_text(encoding="utf-8"))
