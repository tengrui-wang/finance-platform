from __future__ import annotations


def option_leg_payoff(spot: float, option_type: str, strike: float, premium: float, quantity: float = 1.0) -> float:
    intrinsic = max(spot - strike, 0.0) if option_type.lower() == "call" else max(strike - spot, 0.0)
    return quantity * (intrinsic - premium)


def stock_payoff(spot: float, entry: float, quantity: float = 1.0) -> float:
    return quantity * (spot - entry)


def strategy_payoff(strategy: str, spot_prices: list[float], params: dict[str, float]) -> list[float]:
    name = strategy.lower().replace(" ", "_")
    result: list[float] = []
    for s in spot_prices:
        if name == "covered_call":
            value = stock_payoff(s, params["stock_price"], 1) + option_leg_payoff(s, "call", params["k1"], params["p1"], -1)
        elif name == "protective_put":
            value = stock_payoff(s, params["stock_price"], 1) + option_leg_payoff(s, "put", params["k1"], params["p1"], 1)
        elif name == "bull_spread":
            value = option_leg_payoff(s, "call", params["k1"], params["p1"], 1) + option_leg_payoff(s, "call", params["k2"], params["p2"], -1)
        elif name == "bear_spread":
            value = option_leg_payoff(s, "put", params["k1"], params["p1"], 1) + option_leg_payoff(s, "put", params["k2"], params["p2"], -1)
        elif name == "straddle":
            value = option_leg_payoff(s, "call", params["k1"], params["p1"], 1) + option_leg_payoff(s, "put", params["k1"], params["p2"], 1)
        elif name == "strangle":
            value = option_leg_payoff(s, "put", params["k1"], params["p1"], 1) + option_leg_payoff(s, "call", params["k2"], params["p2"], 1)
        elif name == "iron_condor":
            value = (
                option_leg_payoff(s, "put", params["k1"], params["p1"], 1)
                + option_leg_payoff(s, "put", params["k2"], params["p2"], -1)
                + option_leg_payoff(s, "call", params["k3"], params["p3"], -1)
                + option_leg_payoff(s, "call", params["k4"], params["p4"], 1)
            )
        else:
            raise ValueError(f"未知策略 / Unknown Strategy: {strategy}")
        result.append(value)
    return result
