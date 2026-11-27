"""SQLite 保存偏好。进程内的对话窗口由 Harness 管理。"""

from contextlib import closing
from pathlib import Path
import sqlite3


class Memory:
    def __init__(self, path: Path):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.connection() as db, db:
            db.execute("CREATE TABLE IF NOT EXISTS preferences (value TEXT PRIMARY KEY)")

    def connection(self):
        return closing(sqlite3.connect(self.path))

    def remember_preference(self, preference: str) -> dict:
        preference = preference.strip()
        if not 1 <= len(preference) <= 200:
            raise ValueError("偏好需要 1 到 200 个字符")
        with self.connection() as db, db:
            db.execute("INSERT OR IGNORE INTO preferences VALUES (?)", (preference,))
        return {"saved": preference}

    def recent(self) -> list[str]:
        with self.connection() as db:
            return [value for (value,) in db.execute(
                "SELECT value FROM preferences ORDER BY rowid DESC LIMIT 5"
            )]
