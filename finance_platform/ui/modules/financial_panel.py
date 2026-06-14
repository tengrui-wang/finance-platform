from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QGridLayout, QGroupBox, QHBoxLayout, QPushButton

from finance_platform.core.financial import (
    compound_interest,
    future_value,
    payment,
    periods_from_pv_fv,
    present_value,
    rate_from_pv_fv,
    simple_interest,
)
from finance_platform.ui.modules.base import ModulePanel
from finance_platform.ui.widgets import BilingualLabel, FieldGrid


class FinancialPanel(ModulePanel):
    def __init__(self) -> None:
        super().__init__("金融计算器 Financial Calculator")
        box = QGroupBox("货币时间价值")
        layout = QGridLayout(box)
        self.grid = FieldGrid(layout)
        self.target = QComboBox()
        self.target.addItems(["现值 PV", "终值 FV", "年金 PMT", "利率 Rate", "期数 N", "复利 Compound", "单利 Simple"])
        layout.addWidget(BilingualLabel("计算目标", "Target"), 0, 0)
        layout.addWidget(self.target, 0, 1)
        self.grid.add_number("pv", "现值 PV / Present Value", 1000, "金额 Amount", "输入金额；币种保持与 FV、PMT 一致。", 1, 0)
        self.grid.add_number("fv", "终值 FV / Future Value", 1102.5, "金额 Amount", "输入金额；币种保持与 PV、PMT 一致。", 1, 1)
        self.grid.add_number("rate", "利率 Rate / Interest", 0.05, "年化小数 Annualized Decimal", "输入小数格式；0.05 = 5%。如按月计算，请输入月利率。", 2, 0)
        self.grid.add_number("n", "期数 N / Periods", 2, "期数 Periods", "输入总期数，例如 12 表示 12 期。", 2, 1)
        self.grid.add_number("pmt", "年金 PMT / Payment", 0, "金额 Amount", "每期支付金额；币种保持一致。", 3, 0)
        self.grid.add_number("compounds", "复利频率 Compounds", 1, "次/年 Times per Year", "每年复利次数，例如 12 表示按月复利。", 3, 1)
        self.root.addWidget(box)
        row = QHBoxLayout()
        button = QPushButton("计算")
        button.clicked.connect(self.calculate)
        row.addWidget(button)
        row.addStretch(1)
        self.root.addLayout(row)
        self.root.addStretch(1)

    def calculate(self) -> None:
        values = self.grid.values()
        target = self.target.currentText()
        if target.startswith("现值"):
            result = present_value(values["fv"], values["rate"], values["n"], values["pmt"])
            outputs = {"现值 PV / Present Value": result}
        elif target.startswith("终值"):
            result = future_value(values["pv"], values["rate"], values["n"], values["pmt"])
            outputs = {"终值 FV / Future Value": result}
        elif target.startswith("年金"):
            result = payment(values["pv"], values["fv"], values["rate"], values["n"])
            outputs = {"年金 PMT / Payment": result}
        elif target.startswith("利率"):
            result = rate_from_pv_fv(values["pv"], values["fv"], values["n"])
            outputs = {"利率 Rate / Interest": result}
        elif target.startswith("期数"):
            result = periods_from_pv_fv(values["pv"], values["fv"], values["rate"])
            outputs = {"期数 N / Periods": result}
        elif target.startswith("复利"):
            result = compound_interest(values["pv"], values["rate"], values["n"], int(values["compounds"]))
            outputs = {"复利终值 Compound FV": result}
        else:
            result = simple_interest(values["pv"], values["rate"], values["n"])
            outputs = {"单利终值 Simple FV": result}
        formula = "TVM: FV=PV(1+r)^N，PMT 按普通年金公式求解；单利为 PV(1+rN)。"
        risk = "利率口径需保持一致：月利率配月期数，年利率配年期数。"
        self.emit_result(values | {"target": target}, outputs, formula, risk)
