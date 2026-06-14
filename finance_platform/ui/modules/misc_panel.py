from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QGridLayout, QGroupBox, QHBoxLayout, QPushButton

from finance_platform.core.misc import (
    cagr,
    declining_balance_depreciation,
    fx_convert,
    holding_period_return,
    inflation_adjust,
    straight_line_depreciation,
)
from finance_platform.ui.modules.base import ModulePanel
from finance_platform.ui.widgets import BilingualLabel, FieldGrid


class MiscPanel(ModulePanel):
    def __init__(self) -> None:
        super().__init__("其他工具 Other Tools")
        box = QGroupBox("常用金融功能")
        layout = QGridLayout(box)
        self.grid = FieldGrid(layout)
        self.tool = QComboBox()
        self.tool.addItems(["折旧 Depreciation", "汇率换算 FX Calculator", "收益率 Return", "CAGR 年复合增长率", "通胀调整 Inflation Adjustment"])
        layout.addWidget(BilingualLabel("工具", "Tool"), 0, 0)
        layout.addWidget(self.tool, 0, 1)
        self.grid.add_number("amount", "金额 Amount", 1000, "金额 Amount", "FX、折旧或通胀调整金额；币种保持一致。", 1, 0)
        self.grid.add_number("rate", "比率 Rate", 0.05, "小数 Decimal", "汇率、折旧率、通胀率或收益率；0.05 = 5%。", 1, 1)
        self.grid.add_number("begin", "期初值 Begin Value", 1000, "金额 Amount", "投资期初值；币种保持一致。", 2, 0)
        self.grid.add_number("end", "期末值 End Value", 1500, "金额 Amount", "投资期末值；币种保持一致。", 2, 1)
        self.grid.add_number("income", "期间收入 Income", 50, "金额 Amount", "股息、利息或现金收入。", 3, 0)
        self.grid.add_number("years", "年数 Years", 5, "年 Years", "输入年数；0.5 年 = 半年。", 3, 1)
        self.grid.add_number("salvage", "残值 Salvage", 100, "金额 Amount", "折旧残值；币种保持一致。", 4, 0)
        self.root.addWidget(box)
        row = QHBoxLayout()
        calc = QPushButton("计算")
        calc.clicked.connect(self.calculate)
        row.addWidget(calc)
        row.addStretch(1)
        self.root.addLayout(row)
        self.root.addStretch(1)

    def calculate(self) -> None:
        v = self.grid.values()
        tool = self.tool.currentText()
        if tool.startswith("折旧"):
            outputs = {
                "直线折旧 Straight-line Depreciation": straight_line_depreciation(v["amount"], v["salvage"], int(v["years"])),
                "余额递减折旧 Declining Balance": declining_balance_depreciation(v["amount"], v["rate"]),
            }
            formula = "直线折旧=(成本-残值)/年限；余额递减=账面价值×折旧率。"
        elif tool.startswith("汇率"):
            outputs = {"换算金额 Converted Amount": fx_convert(v["amount"], v["rate"])}
            formula = "Converted Amount = Amount × FX Rate。"
        elif tool.startswith("收益率"):
            outputs = {"持有期收益率 Holding Period Return": holding_period_return(v["begin"], v["end"], v["income"])}
            formula = "Return=(End-Begin+Income)/Begin。"
        elif tool.startswith("CAGR"):
            outputs = {"CAGR 年复合增长率": cagr(v["begin"], v["end"], v["years"])}
            formula = "CAGR=(End/Begin)^(1/Years)-1。"
        else:
            outputs = {"通胀调整后价值 Real Value": inflation_adjust(v["amount"], v["rate"], v["years"])}
            formula = "Real Value = Nominal Value / (1+Inflation)^Years。"
        self.emit_result(v | {"tool": tool}, outputs, formula, "手动输入汇率和通胀率仅用于情景计算，不代表实时市场数据。")
