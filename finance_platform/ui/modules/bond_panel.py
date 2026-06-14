from __future__ import annotations

from PySide6.QtWidgets import QGridLayout, QGroupBox, QHBoxLayout, QPushButton

from finance_platform.charts.plotters import plot_line
from finance_platform.core.bond import bond_price, convexity, duration, yield_to_maturity
from finance_platform.ui.modules.base import ModulePanel
from finance_platform.ui.widgets import FieldGrid


class BondPanel(ModulePanel):
    def __init__(self) -> None:
        super().__init__("债券 Bond")
        box = QGroupBox("债券参数")
        layout = QGridLayout(box)
        self.grid = FieldGrid(layout)
        self.grid.add_number("face", "面值 Face Value", 1000, "金额 Amount", "债券面值；币种保持一致。", 0, 0)
        self.grid.add_number("coupon_rate", "票息率 Coupon Rate", 0.05, "年化小数 Annualized Decimal", "年化票面利率；0.05 = 5%。", 0, 1)
        self.grid.add_number("ytm", "到期收益率 YTM", 0.04, "年化小数 Annualized Decimal", "市场要求收益率；0.04 = 4%。", 1, 0)
        self.grid.add_number("years", "期限 Years", 5, "年 Years", "剩余期限；0.5 年 = 半年。", 1, 1)
        self.grid.add_number("frequency", "付息频率 Frequency", 2, "次/年 Times per Year", "每年付息次数；2 = 半年付息。", 2, 0)
        self.grid.add_number("market_price", "市场价 Market Price", 1044.91, "价格 Price", "用于反算 YTM；价格按当前债券币种输入。", 2, 1)
        self.root.addWidget(box)
        row = QHBoxLayout()
        calc = QPushButton("价格、久期、凸性")
        ytm_btn = QPushButton("反算 YTM")
        calc.clicked.connect(self.calculate)
        ytm_btn.clicked.connect(self.solve_ytm)
        row.addWidget(calc)
        row.addWidget(ytm_btn)
        row.addStretch(1)
        self.root.addLayout(row)
        self.root.addStretch(1)

    def calculate_current(self) -> None:
        self.calculate()

    def calculate(self) -> None:
        v = self.grid.values()
        freq = int(v["frequency"])
        price = bond_price(v["face"], v["coupon_rate"], v["ytm"], v["years"], freq)
        dur = duration(v["face"], v["coupon_rate"], v["ytm"], v["years"], freq)
        conv = convexity(v["face"], v["coupon_rate"], v["ytm"], v["years"], freq)
        ytm_values = [max(-0.9, v["ytm"] - 0.03) + i * 0.0015 for i in range(41)]
        prices = [bond_price(v["face"], v["coupon_rate"], y, v["years"], freq) for y in ytm_values]
        fig = plot_line("债券价格-收益率 Price-Yield", "YTM", "债券价格 Bond Price", ytm_values, prices)
        outputs = {"债券价格 Bond Price": price, "麦考利久期 Macaulay Duration": dur["macaulay"], "修正久期 Modified Duration": dur["modified"], "凸性 Convexity": conv}
        self.emit_result(v, outputs, "价格为未来票息和本金按 YTM 折现之和；久期衡量利率敏感度。", "久期凸性是假设收益率曲线平行移动的近似。", fig)

    def solve_ytm(self) -> None:
        v = self.grid.values()
        ytm = yield_to_maturity(v["market_price"], v["face"], v["coupon_rate"], v["years"], int(v["frequency"]))
        self.emit_result(v, {"到期收益率 YTM": ytm}, "YTM 使用二分法求解 Price=ΣCF/(1+y/f)^t。", "YTM 假设持有到期且现金流按相同收益率再投资。")
