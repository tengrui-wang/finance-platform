from __future__ import annotations

from PySide6.QtWidgets import QLabel, QTextEdit, QVBoxLayout, QWidget

from finance_platform.ui.parameter_panel import Card, format_number


class ResultCard(Card):
    def __init__(self, title: str, subtitle: str, min_height: int = 100, parent: QWidget | None = None) -> None:
        super().__init__(title, subtitle, parent)
        self.text = QTextEdit()
        self.text.setReadOnly(True)
        self.text.setMinimumHeight(min_height)
        self.layout.addWidget(self.text)

    def set_text(self, text: str) -> None:
        self.text.setPlainText(text)


class ResultPanel(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("rightPanel")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(12)
        title = QLabel("分析结果")
        title.setObjectName("panelTitle")
        subtitle = QLabel("Results, Formula and Risk")
        subtitle.setObjectName("panelSubtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        self.results = ResultCard("核心结果", "Core Results", 160)
        self.formula = ResultCard("公式说明", "Formula", 100)
        self.risk = ResultCard("风险提示", "Risk Notes", 100)
        self.results.text.setObjectName("resultText")
        layout.addWidget(self.results, 2)
        layout.addWidget(self.formula)
        layout.addWidget(self.risk)
        layout.addStretch(1)
        self.show_empty()

    def show_empty(self) -> None:
        self.results.set_text("暂无结果\nNo results yet. Click Calculate.")
        self.formula.set_text("")
        self.risk.set_text("")

    def update_result(self, outputs: dict, formula: str, risk: str) -> None:
        result_text = "\n".join(f"{k}: {format_number(v) if isinstance(v, float) else v}" for k, v in outputs.items())
        self.results.set_text(result_text)
        self.formula.set_text(formula)
        self.risk.set_text(risk)
