"""Armazenamento local em SQLite com migracoes versionadas (PRAGMA user_version)."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from types import TracebackType

MIGRATIONS: list[str] = [
    # v1: historico de atividades
    """
    CREATE TABLE activity (
        id      INTEGER PRIMARY KEY AUTOINCREMENT,
        ts      TEXT NOT NULL,
        level   TEXT NOT NULL,
        kind    TEXT NOT NULL,
        message TEXT NOT NULL
    );
    CREATE INDEX idx_activity_ts ON activity(ts);
    """,
]

class Database:
    def __init__(self, path: Path | str) -> None:
        self._conn = sqlite3.connect(str(path))
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA foreign_keys = ON")
        self._conn.execute("PRAGMA journal_mode = WAL")

    @property
    def schema_version(self) -> int:
        return int(self._conn.execute("PRAGMA user_version").fetchone()[0])

    def migrate(self) -> None:
        current = self.schema_version
        for version, script in enumerate(MIGRATIONS, start=1):
            if version <= current:
                continue
            with self._conn: # transacao por migracao
                self._conn.executescript(script)
                self._conn.execute(f"PRAGMA user_version = {version}")

    def record_activity(self, kind: str, message: str, level: str = "info") -> None:
        ts = datetime.now(timezone.utc).isoformat()
        with self._conn:
                        self._conn.execute(
                "INSERT INTO activity (ts, level, kind, message) VALUES (?, ?, ?, ?)",
                (ts, level, kind, message),
            )

    def recent_activity(self, limit: int = 50) -> list[sqlite3.Row]:
        cur = self._conn.execute(
            "SELECT id, ts, level, kind, message FROM activity ORDER BY id DESC LIMIT ?",
            (int(limit),),
        )
        return cur.fetchall()

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> Database:
        return self

    def __exit__(
            self,
            exc_type: type[BaseException] | None,
            exc: BaseException | None,
            tb: TracebackType | None,
        ) -> None:
            self.close()