from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QGridLayout, QGroupBox, QHBoxLayout, QPushButton

from finance_platform.charts.plotters import plot_line
from finance_platform.core.strategies import strategy_payoff
from finance_platform.ui.modules.base import ModulePanel
from finance_platform.ui.widgets import BilingualLabel, FieldGrid


class StrategyPanel(ModulePanel):
    def __init__(self) -> None:
        super().__init__("期权策略 Option Strategy")
        box = QGroupBox("策略参数")
        layout = QGridLayout(box)
        self.grid = FieldGrid(layout)
        self.strategy = QComboBox()
        self.strategy.addItems(
            [
                "Covered Call",
                "Protective Put",
                "Bull Spread",
                "Bear Spread",
                "Straddle",
                "Strangle",
                "Iron Condor",
            ]
        )
        layout.addWidget(BilingualLabel("策略", "Strategy"), 0, 0)
        layout.addWidget(self.strategy, 0, 1)
        self.grid.add_number("stock_price", "股票成本 Stock Cost", 100, "价格 Price", "持股策略的股票入场成本；按当前标的币种输入。", 1, 0)
        self.grid.add_number("k1", "执行价 K1 / Strike 1", 95, "价格 Price", "第一腿执行价；按当前标的币种输入。", 1, 1)
        self.grid.add_number("p1", "权利金 P1 / Premium 1", 4, "价格 Price", "第一腿权利金；按当前标的币种输入。", 2, 0)
        self.grid.add_number("k2", "执行价 K2 / Strike 2", 105, "价格 Price", "第二腿执行价；按当前标的币种输入。", 2, 1)
        self.grid.add_number("p2", "权利金 P2 / Premium 2", 3, "价格 Price", "第二腿权利金；按当前标的币种输入。", 3, 0)
        self.grid.add_number("k3", "执行价 K3 / Strike 3", 110, "价格 Price", "第三腿执行价；按当前标的币种输入。", 3, 1)
        self.grid.add_number("p3", "权利金 P3 / Premium 3", 2, "价格 Price", "第三腿权利金；按当前标的币种输入。", 4, 0)
        self.grid.add_number("k4", "执行价 K4 / Strike 4", 120, "价格 Price", "第四腿执行价；按当前标的币种输入。", 4, 1)
        self.grid.add_number("p4", "权利金 P4 / Premium 4", 1, "价格 Price", "第四腿权利金；按当前标的币种输入。", 5, 0)
        self.root.addWidget(box)
        row = QHBoxLayout()
        calc = QPushButton("绘制收益图")
        calc.clicked.connect(self.calculate)
        row.addWidget(calc)
        row.addStretch(1)
        self.root.addLayout(row)
        self.root.addStretch(1)

    def calculate(self) -> None:
        values = self.grid.values()
        strategy = self.strategy.currentText()
        center = values.get("stock_price", values["k1"])
        spots = [center * (0.5 + i * 0.025) for i in range(41)]
        payoffs = strategy_payoff(strategy, spots, values)
        fig = plot_line(f"{strategy} 收益图 Payoff", "标的价格 S / Spot", "盈亏 P/L", spots, payoffs)
        outputs = {
            "最大样本收益 Max Sample P/L": max(payoffs),
            "最大样本亏损 Min Sample P/L": min(payoffs),
            "零轴附近 Breakeven Approx": spots[min(range(len(spots)), key=lambda i: abs(payoffs[i]))],
        }
        self.emit_result(values | {"strategy": strategy}, outputs, "策略收益由股票腿和期权腿到期内在价值减权利金叠加。", "样本区间内最大盈亏不是严格理论边界，复杂策略需检查保证金和行权风险。", fig)
