from __future__ import annotations

from matplotlib.figure import Figure

from finance_platform.charts.matplotlib_config import configure_matplotlib_chinese_font


configure_matplotlib_chinese_font()


def create_figure() -> Figure:
    fig = Figure(figsize=(6, 3.2), dpi=100, tight_layout=True)
    return fig


def plot_line(title: str, x_label: str, y_label: str, x_values: list[float], y_values: list[float]) -> Figure:
    fig = create_figure()
    ax = fig.add_subplot(111)
    ax.plot(x_values, y_values, color="#2563eb", linewidth=2)
    ax.axhline(0, color="#6b7280", linewidth=0.9)
    ax.set_title(title)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.grid(True, alpha=0.25)
    return fig


def plot_two_lines(
    title: str,
    x_label: str,
    y_label: str,
    x_values: list[float],
    series: list[tuple[str, list[float]]],
) -> Figure:
    fig = create_figure()
    ax = fig.add_subplot(111)
    colors = ["#2563eb", "#dc2626", "#059669", "#7c3aed"]
    for index, (name, values) in enumerate(series):
        ax.plot(x_values, values, label=name, color=colors[index % len(colors)], linewidth=2)
    ax.axhline(0, color="#6b7280", linewidth=0.9)
    ax.set_title(title)
    ax.set_xlabel(x_label)
    ax.set_ylabel(y_label)
    ax.grid(True, alpha=0.25)
    ax.legend()
    return fig
