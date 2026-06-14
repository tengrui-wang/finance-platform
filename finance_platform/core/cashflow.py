from __future__ import annotations


def npv(rate: float, cashflows: list[float]) -> float:
    return sum(cf / ((1.0 + rate) ** i) for i, cf in enumerate(cashflows))


def irr(cashflows: list[float], tolerance: float = 1e-8, max_iterations: int = 200) -> float:
    if not any(cf > 0 for cf in cashflows) or not any(cf < 0 for cf in cashflows):
        raise ValueError("IRR 需要至少一个正现金流和一个负现金流")

    def f(x: float) -> float:
        return npv(x, cashflows)

    brackets = [(-0.9999, 10.0)]
    last_rate = -0.9999
    last_value = f(last_rate)
    for i in range(1, 2000):
        rate = -0.9999 + i * (10.9999 / 1999.0)
        value = f(rate)
        if value == 0:
            return rate
        if value * last_value < 0:
            brackets.insert(0, (last_rate, rate))
            break
        last_rate = rate
        last_value = value

    low, high = brackets[0]
    for _ in range(max_iterations):
        mid = (low + high) / 2.0
        value = f(mid)
        if abs(value) < tolerance:
            return mid
        if f(low) * value <= 0:
            high = mid
        else:
            low = mid
    return (low + high) / 2.0


def mirr(cashflows: list[float], finance_rate: float, reinvest_rate: float) -> float:
    n = len(cashflows) - 1
    if n <= 0:
        raise ValueError("MIRR 至少需要两期现金流")
    pv_negative = sum(cf / ((1.0 + finance_rate) ** i) for i, cf in enumerate(cashflows) if cf < 0)
    fv_positive = sum(cf * ((1.0 + reinvest_rate) ** (n - i)) for i, cf in enumerate(cashflows) if cf > 0)
    if pv_negative == 0 or fv_positive == 0:
        raise ValueError("MIRR 需要正负现金流")
    return (fv_positive / abs(pv_negative)) ** (1.0 / n) - 1.0
