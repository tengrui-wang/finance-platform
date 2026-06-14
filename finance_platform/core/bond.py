from __future__ import annotations


def bond_price(face: float, coupon_rate: float, ytm: float, years: float, frequency: int = 2) -> float:
    if face <= 0 or years <= 0 or frequency <= 0:
        raise ValueError("面值 Face、期限 Years 和付息频率 Frequency 必须大于 0")
    periods = int(round(years * frequency))
    coupon = face * coupon_rate / frequency
    discount = 1.0 + ytm / frequency
    return sum(coupon / (discount**i) for i in range(1, periods + 1)) + face / (discount**periods)


def yield_to_maturity(
    price: float,
    face: float,
    coupon_rate: float,
    years: float,
    frequency: int = 2,
    tolerance: float = 1e-8,
    max_iterations: int = 200,
) -> float:
    if price <= 0:
        raise ValueError("债券价格 Price 必须大于 0")
    low = -0.99
    high = 2.0
    for _ in range(max_iterations):
        mid = (low + high) / 2.0
        value = bond_price(face, coupon_rate, mid, years, frequency)
        if abs(value - price) < tolerance:
            return mid
        if value > price:
            low = mid
        else:
            high = mid
    return (low + high) / 2.0


def duration(face: float, coupon_rate: float, ytm: float, years: float, frequency: int = 2) -> dict[str, float]:
    periods = int(round(years * frequency))
    coupon = face * coupon_rate / frequency
    discount = 1.0 + ytm / frequency
    price = bond_price(face, coupon_rate, ytm, years, frequency)
    weighted = 0.0
    for i in range(1, periods + 1):
        cashflow = coupon + (face if i == periods else 0.0)
        weighted += (i / frequency) * cashflow / (discount**i)
    macaulay = weighted / price
    modified = macaulay / discount
    return {"macaulay": macaulay, "modified": modified}


def convexity(face: float, coupon_rate: float, ytm: float, years: float, frequency: int = 2) -> float:
    periods = int(round(years * frequency))
    coupon = face * coupon_rate / frequency
    discount = 1.0 + ytm / frequency
    price = bond_price(face, coupon_rate, ytm, years, frequency)
    total = 0.0
    for i in range(1, periods + 1):
        cashflow = coupon + (face if i == periods else 0.0)
        total += cashflow * i * (i + 1) / (discount ** (i + 2))
    return total / (price * frequency * frequency)
