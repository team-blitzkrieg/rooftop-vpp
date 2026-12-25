"""Local SQLite queue so readings survive internet drops and reboots."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path

KEEP = timedelta(days=7)


class Buffer:
    def __init__(self, path: str | Path, keep: timedelta = KEEP):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path)
        self.db.execute("PRAGMA journal_mode=WAL")
        self.db.execute(
            "CREATE TABLE IF NOT EXISTS queue ("
            " id INTEGER PRIMARY KEY AUTOINCREMENT,"
            " ts TEXT NOT NULL UNIQUE,"
            " body TEXT NOT NULL,"
            " tries INTEGER NOT NULL DEFAULT 0)"
        )
        self.db.commit()
        self.keep = keep

    def put(self, reading: dict) -> None:
        self.db.execute(
            "INSERT OR REPLACE INTO queue (ts, body) VALUES (?, ?)",
            (reading["timestamp"], json.dumps(reading)),
        )
        self.db.commit()

    def oldest(self, limit: int = 100) -> list[tuple[int, dict]]:
        rows = self.db.execute("SELECT id, body FROM queue ORDER BY ts LIMIT ?", (limit,)).fetchall()
        return [(row_id, json.loads(body)) for row_id, body in rows]

    def done(self, row_id: int) -> None:
        self.db.execute("DELETE FROM queue WHERE id = ?", (row_id,))
        self.db.commit()

    def failed(self, row_id: int) -> None:
        self.db.execute("UPDATE queue SET tries = tries + 1 WHERE id = ?", (row_id,))
        self.db.commit()

    def size(self) -> int:
        return self.db.execute("SELECT COUNT(*) FROM queue").fetchone()[0]

    def prune(self, now: datetime | None = None) -> int:
        """Drop readings older than 7 days. Returns how many were dropped."""
        now = now or datetime.now(timezone.utc)
        cutoff = now - self.keep
        dropped = 0
        for row_id, ts in self.db.execute("SELECT id, ts FROM queue").fetchall():
            if datetime.fromisoformat(ts) < cutoff:
                self.db.execute("DELETE FROM queue WHERE id = ?", (row_id,))
                dropped += 1
        self.db.commit()
        return dropped

    def close(self) -> None:
        self.db.close()
