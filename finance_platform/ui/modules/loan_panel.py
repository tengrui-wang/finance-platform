from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QGridLayout, QGroupBox, QHBoxLayout, QPushButton

from finance_platform.charts.plotters import plot_two_lines
from finance_platform.core.loan import equal_payment_schedule, equal_principal_schedule
from finance_platform.ui.modules.base import ModulePanel
from finance_platform.ui.widgets import BilingualLabel, FieldGrid


class LoanPanel(ModulePanel):
    def __init__(self) -> None:
        super().__init__("贷款 Loan")
        box = QGroupBox("贷款参数")
        layout = QGridLayout(box)
        self.grid = FieldGrid(layout)
        self.method = QComboBox()
        self.method.addItems(["等额本息 Equal Payment", "等额本金 Equal Principal"])
        layout.addWidget(BilingualLabel("还款方式", "Method"), 0, 0)
        layout.addWidget(self.method, 0, 1)
        self.grid.add_number("principal", "本金 Principal", 1_000_000, "金额 Amount", "贷款本金；币种保持一致。", 1, 0)
        self.grid.add_number("annual_rate", "年利率 Annual Rate", 0.045, "年化小数 Annualized Decimal", "输入年化小数；0.045 = 4.5%。", 1, 1)
        self.grid.add_number("months", "期数 Months", 360, "月 Months", "还款总月数；例如 360 = 30 年。", 2, 0)
        self.root.addWidget(box)
        row = QHBoxLayout()
        button = QPushButton("生成还款计划")
        button.clicked.connect(self.calculate)
        row.addWidget(button)
        row.addStretch(1)
        self.root.addLayout(row)
        self.root.addStretch(1)

    def calculate(self) -> None:
        values = self.grid.values()
        months = int(values["months"])
        if self.method.currentIndex() == 0:
            summary, rows = equal_payment_schedule(values["principal"], values["annual_rate"], months)
            method = "等额本息 Equal Payment"
        else:
            summary, rows = equal_principal_schedule(values["principal"], values["annual_rate"], months)
            method = "等额本金 Equal Principal"
        fig_rows = rows[: min(120, len(rows))]
        x = [row["month"] for row in fig_rows]
        fig = plot_two_lines(
            "还款计划 Amortization",
            "月份 Month",
            "金额 Amount",
            x,
            [("本金 Principal", [row["principal"] for row in fig_rows]), ("利息 Interest", [row["interest"] for row in fig_rows])],
        )
        outputs = {
            "首月/月供 Payment": summary.monthly_payment,
            "总还款 Total Payment": summary.total_payment,
            "总利息 Total Interest": summary.total_interest,
        }
        self.emit_result(values | {"method": method}, outputs, "月供按月利率折现；等额本金每月本金固定。", "提前还款、浮动利率和手续费会改变真实成本。", fig, rows)
