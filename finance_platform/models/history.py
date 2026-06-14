from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class HistoryRecord:
    module: str
    inputs: dict
    outputs: dict
    formula: str = ""
    risk_note: str = ""
