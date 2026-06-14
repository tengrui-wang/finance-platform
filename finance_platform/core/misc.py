from __future__ import annotations


def straight_line_depreciation(cost: float, salvage: float, years: int) -> float:
    if years <= 0:
        raise ValueError("年限 Years 必须大于 0")
    return (cost - salvage) / years


def declining_balance_depreciation(book_value: float, rate: float) -> float:
    return book_value * rate


def fx_convert(amount: float, rate: float) -> float:
    return amount * rate


def holding_period_return(begin_value: float, end_value: float, income: float = 0.0) -> float:
    if begin_value == 0:
        raise ValueError("期初价值 Begin Value 不能为 0")
    return (end_value - begin_value + income) / begin_value


def cagr(begin_value: float, end_value: float, years: float) -> float:
    if begin_value <= 0 or end_value <= 0 or years <= 0:
        raise ValueError("期初值、期末值和年数必须大于 0")
    return (end_value / begin_value) ** (1.0 / years) - 1.0


def inflation_adjust(value: float, inflation_rate: float, years: float) -> float:
    return value / ((1.0 + inflation_rate) ** years)
