import sqlite3

from datetime import datetime, timezone
from pathlib import Path

from app.core.config import settings


class MetadataService:

    def __init__(self, db_path:Path = None):
        self.db_path = db_path or settings.STORAGE_DIR.parent / "data" / "clouddrop.db"
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        self._initialize()

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def _initialize(self):

        with self._connect() as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS files (
                    file_id TEXT PRIMARY KEY,
                    file_name TEXT NOT NULL,
                    content_type TEXT NOT NULL,
                    size INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def create(
        self,
        file_id: str,
        file_name: str,
        content_type: str,
        size: int
    ):

        created_at = datetime.now(timezone.utc).isoformat()

        with self._connect() as conn:

            conn.execute(
                """
                INSERT INTO files
                (file_id, file_name, content_type, size, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    file_id,
                    file_name,
                    content_type,
                    size,
                    created_at
                )
            )

    def get(self, file_id: str):

        with self._connect() as conn:

            conn.row_factory = sqlite3.Row

            row = conn.execute(
                "SELECT * FROM files WHERE file_id = ?",
                (file_id,)
            ).fetchone()

            return dict(row) if row else None

    def list_all(self):

        with self._connect() as conn:

            conn.row_factory = sqlite3.Row

            rows = conn.execute(
                "SELECT * FROM files ORDER BY created_at DESC"
            ).fetchall()

            return [dict(row) for row in rows]

    def delete(self, file_id: str):

        with self._connect() as conn:

            cursor = conn.execute(
                "DELETE FROM files WHERE file_id = ?",
                (file_id,)
            )

            return cursor.rowcount > 0