from __future__ import annotations

import json
import os
import sqlite3
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any


APP_DIR = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "FinancePlatform"
DEFAULT_DB_PATH = APP_DIR / "finance_platform.db"


class Database:
    def __init__(self, path: Path | str = DEFAULT_DB_PATH) -> None:
        self.path = self._resolve_writable_path(Path(path))
        self._init_schema()

    def _resolve_writable_path(self, requested: Path) -> Path:
        candidates = [requested]
        local_app_data = os.environ.get("LOCALAPPDATA")
        local_app_data_path = Path(local_app_data) / "FinancePlatform" / "finance_platform.db" if local_app_data else DEFAULT_DB_PATH
        if local_app_data_path not in candidates:
            candidates.append(local_app_data_path)
        candidates.append(Path(tempfile.gettempdir()) / "FinancePlatform" / "finance_platform.db")
        last_error: Exception | None = None
        for candidate in candidates:
            try:
                candidate.parent.mkdir(parents=True, exist_ok=True)
                test_conn = sqlite3.connect(candidate)
                test_conn.execute("CREATE TABLE IF NOT EXISTS __write_test (id INTEGER)")
                test_conn.execute("DROP TABLE IF EXISTS __write_test")
                test_conn.commit()
                test_conn.close()
                return candidate
            except (OSError, sqlite3.Error) as exc:
                last_error = exc
        raise PermissionError(f"无法创建数据库目录 / Cannot create database directory: {last_error}")

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self.connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    module TEXT NOT NULL,
                    inputs_json TEXT NOT NULL,
                    outputs_json TEXT NOT NULL,
                    formula TEXT,
                    risk_note TEXT
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS projects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    name TEXT NOT NULL,
                    notes TEXT,
                    payload_json TEXT NOT NULL
                )
                """
            )

    def add_history(self, module: str, inputs: dict[str, Any], outputs: dict[str, Any], formula: str = "", risk_note: str = "") -> int:
        created_at = datetime.now().isoformat(timespec="seconds")
        with self.connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO history (created_at, module, inputs_json, outputs_json, formula, risk_note)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    created_at,
                    module,
                    json.dumps(inputs, ensure_ascii=False),
                    json.dumps(outputs, ensure_ascii=False),
                    formula,
                    risk_note,
                ),
            )
            return int(cursor.lastrowid)

    def list_history(self, limit: int = 200) -> list[dict[str, Any]]:
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT id, created_at, module, inputs_json, outputs_json, formula, risk_note
                FROM history
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        result: list[dict[str, Any]] = []
        for row in rows:
            result.append(
                {
                    "id": row["id"],
                    "created_at": row["created_at"],
                    "module": row["module"],
                    "inputs": json.loads(row["inputs_json"]),
                    "outputs": json.loads(row["outputs_json"]),
                    "formula": row["formula"] or "",
                    "risk_note": row["risk_note"] or "",
                }
            )
        return result

    def save_project(self, name: str, payload: dict[str, Any], notes: str = "") -> int:
        now = datetime.now().isoformat(timespec="seconds")
        with self.connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO projects (created_at, updated_at, name, notes, payload_json)
                VALUES (?, ?, ?, ?, ?)
                """,
                (now, now, name, notes, json.dumps(payload, ensure_ascii=False)),
            )
            return int(cursor.lastrowid)
