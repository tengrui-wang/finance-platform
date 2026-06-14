from __future__ import annotations

from math import log


def future_value(pv: float, rate: float, nper: float, pmt: float = 0.0, due: bool = False) -> float:
    if rate == 0:
        return pv + pmt * nper
    factor = (1.0 + rate) ** nper
    timing = 1.0 + rate if due else 1.0
    return pv * factor + pmt * timing * (factor - 1.0) / rate


def present_value(fv: float, rate: float, nper: float, pmt: float = 0.0, due: bool = False) -> float:
    if rate == 0:
        return fv - pmt * nper
    factor = (1.0 + rate) ** nper
    timing = 1.0 + rate if due else 1.0
    return (fv - pmt * timing * (factor - 1.0) / rate) / factor


def payment(pv: float, fv: float, rate: float, nper: float, due: bool = False) -> float:
    if nper <= 0:
        raise ValueError("期数 N / Periods 必须大于 0")
    if rate == 0:
        return (fv - pv) / nper
    factor = (1.0 + rate) ** nper
    timing = 1.0 + rate if due else 1.0
    return (fv - pv * factor) * rate / (timing * (factor - 1.0))


def compound_interest(principal: float, annual_rate: float, years: float, compounds_per_year: int = 1) -> float:
    if compounds_per_year <= 0:
        raise ValueError("复利频率 / Compounds per Year 必须大于 0")
    return principal * (1.0 + annual_rate / compounds_per_year) ** (compounds_per_year * years)


def simple_interest(principal: float, annual_rate: float, years: float) -> float:
    return principal * (1.0 + annual_rate * years)


def rate_from_pv_fv(pv: float, fv: float, nper: float) -> float:
    if pv <= 0 or fv <= 0 or nper <= 0:
        raise ValueError("PV、FV 和 N 必须大于 0")
    return (fv / pv) ** (1.0 / nper) - 1.0


def periods_from_pv_fv(pv: float, fv: float, rate: float) -> float:
    if pv <= 0 or fv <= 0 or rate <= -1 or rate == 0:
        raise ValueError("PV、FV 必须大于 0，利率 Rate 不能为 0 或小于等于 -100%")
    return log(fv / pv) / log(1.0 + rate)
