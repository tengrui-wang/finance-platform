from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LoanSummary:
    monthly_payment: float
    total_payment: float
    total_interest: float


def equal_payment_schedule(principal: float, annual_rate: float, months: int) -> tuple[LoanSummary, list[dict[str, float]]]:
    if principal <= 0 or months <= 0:
        raise ValueError("贷款本金 Principal 和期数 Months 必须大于 0")
    monthly_rate = annual_rate / 12.0
    if monthly_rate == 0:
        payment = principal / months
    else:
        payment = principal * monthly_rate * (1 + monthly_rate) ** months / ((1 + monthly_rate) ** months - 1)
    balance = principal
    rows: list[dict[str, float]] = []
    total_interest = 0.0
    for month in range(1, months + 1):
        interest = balance * monthly_rate
        principal_paid = payment - interest
        balance = max(0.0, balance - principal_paid)
        total_interest += interest
        rows.append({"month": month, "payment": payment, "principal": principal_paid, "interest": interest, "balance": balance})
    summary = LoanSummary(payment, payment * months, total_interest)
    return summary, rows


def equal_principal_schedule(principal: float, annual_rate: float, months: int) -> tuple[LoanSummary, list[dict[str, float]]]:
    if principal <= 0 or months <= 0:
        raise ValueError("贷款本金 Principal 和期数 Months 必须大于 0")
    monthly_rate = annual_rate / 12.0
    principal_paid = principal / months
    balance = principal
    rows: list[dict[str, float]] = []
    total_payment = 0.0
    total_interest = 0.0
    first_payment = 0.0
    for month in range(1, months + 1):
        interest = balance * monthly_rate
        payment = principal_paid + interest
        if month == 1:
            first_payment = payment
        balance = max(0.0, balance - principal_paid)
        total_payment += payment
        total_interest += interest
        rows.append({"month": month, "payment": payment, "principal": principal_paid, "interest": interest, "balance": balance})
    summary = LoanSummary(first_payment, total_payment, total_interest)
    return summary, rows
