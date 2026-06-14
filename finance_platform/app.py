from __future__ import annotations

import logging
import os
import sys
import tempfile
import traceback
from pathlib import Path

from PySide6.QtCore import QEvent, QObject
from PySide6.QtWidgets import QApplication, QMessageBox

from finance_platform.ui.main_window import MainWindow


_RUN_COUNT = 0
_QAPP_CREATE_COUNT = 0
_MAINWINDOW_CREATE_COUNT = 0
_MAINWINDOW_SHOW_COUNT = 0


def _log_path(filename: str = "startup.log") -> Path:
    base = os.environ.get("LOCALAPPDATA")
    candidates = []
    if base:
        candidates.append(Path(base) / "FinancePlatform" / "logs")
    candidates.append(Path.home() / "AppData" / "Local" / "FinancePlatform" / "logs")
    candidates.append(Path(tempfile.gettempdir()) / "FinancePlatform" / "logs")
    for path in candidates:
        try:
            path.mkdir(parents=True, exist_ok=True)
            probe = path / ".write_test"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink(missing_ok=True)
            return path / filename
        except OSError:
            continue
    return Path.cwd() / filename


def configure_logging() -> Path:
    path = _log_path("startup.log")
    logging.basicConfig(
        filename=path,
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        encoding="utf-8",
        filemode="w",
        force=True,
    )
    logging.info("startup_log=%s", path)
    logging.info("process_start frozen=%s argv=%s executable=%s", getattr(sys, "frozen", False), sys.argv, sys.executable)
    return path


def _top_level_summary(app: QApplication) -> str:
    widgets = app.topLevelWidgets()
    if not widgets:
        return "count=0 widgets=[]"
    parts = []
    for widget in widgets:
        parts.append(
            f"{widget.__class__.__name__}(title={widget.windowTitle()!r}, "
            f"object={widget.objectName()!r}, visible={widget.isVisible()}, "
            f"size={widget.size().width()}x{widget.size().height()})"
        )
    return f"count={len(widgets)} widgets=[{'; '.join(parts)}]"


class StartupWidgetLogger(QObject):
    def eventFilter(self, obj, event) -> bool:
        if event.type() in {QEvent.Show, QEvent.Hide, QEvent.Close} and hasattr(obj, "isWindow") and obj.isWindow():
            logging.info(
                "top_level_event type=%s class=%s title=%r visible=%s stack=%s",
                event.type(),
                obj.__class__.__name__,
                obj.windowTitle(),
                obj.isVisible(),
                "".join(traceback.format_stack(limit=8)).replace("\n", " | "),
            )
        return False


def run() -> int:
    global _RUN_COUNT, _QAPP_CREATE_COUNT, _MAINWINDOW_CREATE_COUNT, _MAINWINDOW_SHOW_COUNT
    _RUN_COUNT += 1
    log_file = configure_logging()
    logging.info("enter_run count=%s", _RUN_COUNT)
    app = QApplication.instance()
    owns_app = app is None
    if app is None:
        _QAPP_CREATE_COUNT += 1
        logging.info("create_qapplication count=%s", _QAPP_CREATE_COUNT)
        app = QApplication(sys.argv)
    else:
        logging.info("reuse_existing_qapplication")
    logging.info("after_qapplication %s", _top_level_summary(app))
    startup_widget_logger = StartupWidgetLogger()
    app.installEventFilter(startup_widget_logger)
    app._startup_widget_logger = startup_widget_logger

    fatal_dialog_shown = False

    def show_exception(exc_type, exc, tb) -> None:
        nonlocal fatal_dialog_shown
        logging.critical("Unhandled exception", exc_info=(exc_type, exc, tb))
        if fatal_dialog_shown:
            return
        fatal_dialog_shown = True
        message = "".join(traceback.format_exception_only(exc_type, exc)).strip()
        QMessageBox.critical(
            None,
            "启动错误 Startup Error",
            f"{message}\n\n日志文件 Log file:\n{log_file}",
        )

    sys.excepthook = show_exception
    try:
        logging.info("before_mainwindow_create %s", _top_level_summary(app))
        _MAINWINDOW_CREATE_COUNT += 1
        window = MainWindow()
        logging.info("after_mainwindow_create count=%s %s", _MAINWINDOW_CREATE_COUNT, _top_level_summary(app))
        _MAINWINDOW_SHOW_COUNT += 1
        window.show()
        logging.info("after_mainwindow_show count=%s %s", _MAINWINDOW_SHOW_COUNT, _top_level_summary(app))
        return app.exec() if owns_app else 0
    except Exception:
        exc_type, exc, tb = sys.exc_info()
        show_exception(exc_type, exc, tb)
        return 1
