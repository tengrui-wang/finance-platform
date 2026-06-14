from __future__ import annotations

from dataclasses import dataclass
from math import erf, exp, log, pi, sqrt


OptionType = str


@dataclass(frozen=True)
class OptionInputs:
    spot: float
    strike: float
    time_to_maturity: float
    rate: float
    volatility: float
    dividend_yield: float = 0.0
    option_type: OptionType = "call"


@dataclass(frozen=True)
class Greeks:
    delta: float
    gamma: float
    theta: float
    vega: float
    rho: float


def norm_cdf(x: float) -> float:
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))


def norm_pdf(x: float) -> float:
    return exp(-0.5 * x * x) / sqrt(2.0 * pi)


def _validate(inputs: OptionInputs) -> None:
    if inputs.spot <= 0 or inputs.strike <= 0:
        raise ValueError("标的价格 S / Spot 和执行价 K / Strike 必须大于 0")
    if inputs.time_to_maturity <= 0:
        raise ValueError("到期时间 T / Time 必须大于 0")
    if inputs.volatility <= 0:
        raise ValueError("波动率 σ / Volatility 必须大于 0")
    if inputs.option_type.lower() not in {"call", "put"}:
        raise ValueError("期权类型 / Option Type 必须为 call 或 put")


def d1_d2(inputs: OptionInputs) -> tuple[float, float]:
    _validate(inputs)
    s = inputs.spot
    k = inputs.strike
    t = inputs.time_to_maturity
    r = inputs.rate
    sigma = inputs.volatility
    q = inputs.dividend_yield
    d1 = (log(s / k) + (r - q + 0.5 * sigma * sigma) * t) / (sigma * sqrt(t))
    d2 = d1 - sigma * sqrt(t)
    return d1, d2


def black_scholes_price(inputs: OptionInputs) -> float:
    d1, d2 = d1_d2(inputs)
    s = inputs.spot
    k = inputs.strike
    t = inputs.time_to_maturity
    r = inputs.rate
    q = inputs.dividend_yield
    if inputs.option_type.lower() == "call":
        return s * exp(-q * t) * norm_cdf(d1) - k * exp(-r * t) * norm_cdf(d2)
    return k * exp(-r * t) * norm_cdf(-d2) - s * exp(-q * t) * norm_cdf(-d1)


def black_scholes_greeks(inputs: OptionInputs) -> Greeks:
    d1, d2 = d1_d2(inputs)
    s = inputs.spot
    k = inputs.strike
    t = inputs.time_to_maturity
    r = inputs.rate
    sigma = inputs.volatility
    q = inputs.dividend_yield
    discount_q = exp(-q * t)
    discount_r = exp(-r * t)
    gamma = discount_q * norm_pdf(d1) / (s * sigma * sqrt(t))
    vega = s * discount_q * norm_pdf(d1) * sqrt(t)

    if inputs.option_type.lower() == "call":
        delta = discount_q * norm_cdf(d1)
        theta = (
            -s * discount_q * norm_pdf(d1) * sigma / (2.0 * sqrt(t))
            - r * k * discount_r * norm_cdf(d2)
            + q * s * discount_q * norm_cdf(d1)
        )
        rho = k * t * discount_r * norm_cdf(d2)
    else:
        delta = discount_q * (norm_cdf(d1) - 1.0)
        theta = (
            -s * discount_q * norm_pdf(d1) * sigma / (2.0 * sqrt(t))
            + r * k * discount_r * norm_cdf(-d2)
            - q * s * discount_q * norm_cdf(-d1)
        )
        rho = -k * t * discount_r * norm_cdf(-d2)
    return Greeks(delta=delta, gamma=gamma, theta=theta, vega=vega, rho=rho)


def implied_volatility(
    market_price: float,
    spot: float,
    strike: float,
    time_to_maturity: float,
    rate: float,
    dividend_yield: float = 0.0,
    option_type: OptionType = "call",
    low: float = 1e-6,
    high: float = 5.0,
    tolerance: float = 1e-8,
    max_iterations: int = 200,
) -> float:
    if market_price <= 0:
        raise ValueError("市场价格 / Market Price 必须大于 0")
    lo = low
    hi = high
    for _ in range(max_iterations):
        mid = (lo + hi) / 2.0
        price = black_scholes_price(
            OptionInputs(spot, strike, time_to_maturity, rate, mid, dividend_yield, option_type)
        )
        if abs(price - market_price) < tolerance:
            return mid
        if price > market_price:
            hi = mid
        else:
            lo = mid
    return (lo + hi) / 2.0


def payoff(option_type: OptionType, spot_prices: list[float], strike: float, premium: float = 0.0) -> list[float]:
    kind = option_type.lower()
    if kind not in {"call", "put"}:
        raise ValueError("期权类型 / Option Type 必须为 call 或 put")
    values: list[float] = []
    for s in spot_prices:
        intrinsic = max(s - strike, 0.0) if kind == "call" else max(strike - s, 0.0)
        values.append(intrinsic - premium)
    return values


def sensitivity_grid(
    base: OptionInputs,
    spot_steps: int = 21,
    vol_steps: int = 11,
    spot_range: float = 0.30,
    vol_range: float = 0.50,
) -> list[dict[str, float]]:
    s_min = base.spot * (1.0 - spot_range)
    s_max = base.spot * (1.0 + spot_range)
    v_min = max(0.0001, base.volatility * (1.0 - vol_range))
    v_max = base.volatility * (1.0 + vol_range)
    rows: list[dict[str, float]] = []
    for i in range(spot_steps):
        s = s_min + (s_max - s_min) * i / max(spot_steps - 1, 1)
        for j in range(vol_steps):
            vol = v_min + (v_max - v_min) * j / max(vol_steps - 1, 1)
            price = black_scholes_price(
                OptionInputs(s, base.strike, base.time_to_maturity, base.rate, vol, base.dividend_yield, base.option_type)
            )
            rows.append({"S": s, "sigma": vol, "price": price})
    return rows
