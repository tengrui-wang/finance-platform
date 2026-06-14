from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QGridLayout, QGroupBox, QHBoxLayout, QPushButton, QTableWidget, QTableWidgetItem

from finance_platform.charts.plotters import plot_line
from finance_platform.core.cashflow import irr, mirr, npv
from finance_platform.ui.modules.base import ModulePanel
from finance_platform.ui.widgets import FieldGrid, parse_float


class CashFlowPanel(ModulePanel):
    def __init__(self) -> None:
        super().__init__("现金流 Cash Flow")
        params = QGroupBox("折现参数")
        layout = QGridLayout(params)
        self.grid = FieldGrid(layout)
        self.grid.add_number("rate", "折现率 r / Discount Rate", 0.1, "年化小数 Annualized Decimal", "NPV 折现率；0.1 = 10%。现金流若按月，请使用月折现率。", 0, 0)
        self.grid.add_number("finance_rate", "融资率 Finance Rate", 0.08, "年化小数 Annualized Decimal", "MIRR 负现金流融资率；0.08 = 8%。", 0, 1)
        self.grid.add_number("reinvest_rate", "再投资率 Reinvest Rate", 0.1, "年化小数 Annualized Decimal", "MIRR 正现金流再投资率；0.1 = 10%。", 1, 0)
        self.root.addWidget(params)
        self.table = QTableWidget(5, 2)
        self.table.setHorizontalHeaderLabels(["期数", "现金流"])
        defaults = [-1000, 300, 420, 680, 0]
        for row, cf in enumerate(defaults):
            self.table.setItem(row, 0, QTableWidgetItem(str(row)))
            item = QTableWidgetItem(str(cf))
            item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.table.setItem(row, 1, item)
        self.root.addWidget(self.table, 1)
        buttons = QHBoxLayout()
        add = QPushButton("增加行")
        remove = QPushButton("删除行")
        calc = QPushButton("计算 NPV / IRR / MIRR")
        add.clicked.connect(lambda: self.table.insertRow(self.table.rowCount()))
        remove.clicked.connect(lambda: self.table.removeRow(max(0, self.table.rowCount() - 1)))
        calc.clicked.connect(self.calculate)
        buttons.addWidget(add)
        buttons.addWidget(remove)
        buttons.addWidget(calc)
        buttons.addStretch(1)
        self.root.addLayout(buttons)

    def cashflows(self) -> list[float]:
        values: list[float] = []
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 1)
            if item and item.text().strip():
                values.append(parse_float(item.text()))
        return values

    def calculate(self) -> None:
        values = self.grid.values()
        flows = self.cashflows()
        outputs = {
            "净现值 NPV": npv(values["rate"], flows),
            "内部收益率 IRR": irr(flows),
            "修正内部收益率 MIRR": mirr(flows, values["finance_rate"], values["reinvest_rate"]),
        }
        cumulative = []
        total = 0.0
        for cf in flows:
            total += cf
            cumulative.append(total)
        fig = plot_line("累计现金流 Cumulative Cash Flow", "期数 Period", "累计金额 Cumulative Amount", list(range(len(cumulative))), cumulative)
        rows = [{"period": i, "cashflow": cf, "cumulative": cumulative[i]} for i, cf in enumerate(flows)]
        self.emit_result(values | {"cashflows": flows}, outputs, "NPV=Σ CFt/(1+r)^t；IRR 令 NPV=0；MIRR 分离融资率与再投资率。", "多重正负号现金流可能产生多个 IRR，需结合 NPV 曲线判断。", fig, rows)
