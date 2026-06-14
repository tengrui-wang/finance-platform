from __future__ import annotations

from pathlib import Path

import matplotlib
from matplotlib import font_manager


PREFERRED_CHINESE_FONTS = [
    "Microsoft YaHei",
    "SimHei",
    "Noto Sans CJK SC",
    "Noto Sans CJK",
    "Source Han Sans SC",
    "WenQuanYi Micro Hei",
    "Arial Unicode MS",
]


def configure_matplotlib_chinese_font() -> str:
    available = {font.name for font in font_manager.fontManager.ttflist}
    selected = ""
    for name in PREFERRED_CHINESE_FONTS:
        if name in available:
            selected = name
            break

    if not selected:
        windows_font_dir = Path("C:/Windows/Fonts")
        candidates = ["msyh.ttc", "msyh.ttf", "simhei.ttf", "NotoSansCJK-Regular.ttc"]
        for filename in candidates:
            path = windows_font_dir / filename
            if path.exists():
                font_manager.fontManager.addfont(str(path))
                selected = font_manager.FontProperties(fname=str(path)).get_name()
                break

    font_list = [selected] if selected else []
    font_list.extend(["DejaVu Sans", "Arial", "sans-serif"])
    matplotlib.rcParams["font.sans-serif"] = font_list
    matplotlib.rcParams["axes.unicode_minus"] = False
    return selected
