from __future__ import annotations

from PySide6.QtWidgets import QComboBox, QGridLayout, QGroupBox, QHBoxLayout, QPushButton

from finance_platform.charts.plotters import plot_line, plot_two_lines
from finance_platform.core.options import (
    OptionInputs,
    black_scholes_greeks,
    black_scholes_price,
    implied_volatility,
    payoff,
    sensitivity_grid,
)
from finance_platform.ui.modules.base import ModulePanel
from finance_platform.ui.widgets import BilingualLabel, FieldGrid


class OptionPanel(ModulePanel):
    def __init__(self) -> None:
        super().__init__("期权 Option")
        box = QGroupBox("基础参数")
        grid_layout = QGridLayout(box)
        grid_layout.setHorizontalSpacing(12)
        self.grid = FieldGrid(grid_layout)
        self.option_type = QComboBox()
        self.option_type.addItems(["看涨 Call", "看跌 Put"])
        grid_layout.addWidget(BilingualLabel("期权类型", "Option Type"), 0, 0)
        grid_layout.addWidget(self.option_type, 0, 1)
        self.grid.add_number("spot", "标的价格 S / Spot", 100, "价格 Price", "价格可以按当前标的币种输入，例如 USD、CNY、JPY。", 1, 0)
        self.grid.add_number("strike", "执行价 K / Strike", 100, "价格 Price", "执行价格可以按当前标的币种输入，例如 USD、CNY、JPY。", 1, 1)
        self.grid.add_number("time", "到期 T / Time", 1, "年 Years", "输入年化期限；0.5 年 = 半年。", 2, 0)
        self.grid.add_number("rate", "无风险利率 r / Risk-free Rate", 0.05, "年化小数 Annualized Decimal", "输入年化小数；0.05 = 5%。", 2, 1)
        self.grid.add_number("vol", "波动率 σ / Volatility", 0.2, "年化小数 Annualized Decimal", "输入年化小数；0.2 = 20%。", 3, 0)
        self.grid.add_number("dividend", "股息率 q / Dividend Yield", 0.0, "年化小数 Annualized Decimal", "输入年化小数；0.02 = 2%。", 3, 1)
        self.grid.add_number("market", "市场价 Market Price", 10.45, "价格 Price", "用于反算 IV；价格可以按当前标的币种输入。", 4, 0)
        self.root.addWidget(box)

        buttons = QHBoxLayout()
        calc = QPushButton("定价与 Greeks")
        iv = QPushButton("反算 IV")
        sens = QPushButton("敏感性分析")
        calc.clicked.connect(self.calculate_price)
        iv.clicked.connect(self.calculate_iv)
        sens.clicked.connect(self.calculate_sensitivity)
        buttons.addWidget(calc)
        buttons.addWidget(iv)
        buttons.addWidget(sens)
        buttons.addStretch(1)
        self.root.addLayout(buttons)
        self.root.addStretch(1)

    def calculate_current(self) -> None:
        self.calculate_price()

    def _inputs(self) -> tuple[dict, OptionInputs]:
        values = self.grid.values()
        option_type = "call" if self.option_type.currentIndex() == 0 else "put"
        inputs = OptionInputs(
            values["spot"],
            values["strike"],
            values["time"],
            values["rate"],
            values["vol"],
            values["dividend"],
            option_type,
        )
        payload = values | {"option_type": option_type}
        return payload, inputs

    def calculate_price(self) -> None:
        payload, inputs = self._inputs()
        price = black_scholes_price(inputs)
        greeks = black_scholes_greeks(inputs)
        spots = [inputs.spot * (0.5 + i * 0.025) for i in range(41)]
        payoff_values = payoff(inputs.option_type, spots, inputs.strike, price)
        fig = plot_line("收益图 Payoff Chart", "标的价格 S / Spot", "盈亏 P/L", spots, payoff_values)
        outputs = {
            "理论价格 Price": price,
            "Delta": greeks.delta,
            "Gamma": greeks.gamma,
            "Theta": greeks.theta,
            "Vega": greeks.vega,
            "Rho": greeks.rho,
        }
        formula = "BSM: d1=[ln(S/K)+(r-q+0.5σ²)T]/(σ√T)，Call=S e^-qT N(d1)-K e^-rT N(d2)。"
        risk = "模型假设连续交易、常数波动率和利率；实际市场跳跃、流动性和波动率微笑会造成偏差。"
        self.emit_result(payload, outputs, formula, risk, fig)

    def calculate_iv(self) -> None:
        payload, inputs = self._inputs()
        iv = implied_volatility(payload["market"], inputs.spot, inputs.strike, inputs.time_to_maturity, inputs.rate, inputs.dividend_yield, inputs.option_type)
        payload["market_price"] = payload["market"]
        outputs = {"隐含波动率 IV / Implied Volatility": iv}
        formula = "IV 使用二分法求解：Market Price = BSM(S,K,T,r,σ,q)。"
        risk = "IV 是模型反推参数，不等同于未来实际波动率。"
        self.emit_result(payload, outputs, formula, risk)

    def calculate_sensitivity(self) -> None:
        payload, inputs = self._inputs()
        rows = sensitivity_grid(inputs)
        spots = sorted({row["S"] for row in rows})
        low_vol = min(row["sigma"] for row in rows)
        high_vol = max(row["sigma"] for row in rows)
        low_prices = [row["price"] for row in rows if abs(row["sigma"] - low_vol) < 1e-12]
        high_prices = [row["price"] for row in rows if abs(row["sigma"] - high_vol) < 1e-12]
        fig = plot_two_lines(
            "敏感性分析 Sensitivity Analysis",
            "标的价格 S / Spot",
            "期权价格 Option Price",
            spots,
            [(f"低波动率 Low σ={low_vol:.2%}", low_prices), (f"高波动率 High σ={high_vol:.2%}", high_prices)],
        )
        outputs = {
            "样本点 Points": len(rows),
            "最低价格 Min Price": min(row["price"] for row in rows),
            "最高价格 Max Price": max(row["price"] for row in rows),
        }
        self.emit_result(payload, outputs, "价格对 S 与 σ 的网格敏感性分析。", "敏感性结果依赖范围设置，不能替代情景压力测试。", fig, rows)
