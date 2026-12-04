import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "hermes_reports.db"

class ReportRepository:
    def __init__(self, db_path=DB_PATH):
        self.db_path = str(db_path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    def connect(self):
        return sqlite3.connect(self.db_path)

    def initialize(self):
        with self.connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_path TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    result_json TEXT NOT NULL
                )
            """)

    def save(self, project_path, result):
        created_at = datetime.now(timezone.utc).isoformat()

        with self.connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO reports(project_path, created_at, result_json)
                VALUES (?, ?, ?)
                """,
                (str(project_path), created_at, json.dumps(result, ensure_ascii=False))
            )

            return cursor.lastrowid

    def history(self, limit=50):
        with self.connect() as conn:
            rows = conn.execute(
                """
                SELECT id, project_path, created_at, result_json
                FROM reports ORDER BY id DESC LIMIT ?
                """,
                (limit,)
            ).fetchall()

        return [
            {
                "id": row[0],
                "project_path": row[1],
                "created_at": row[2],
                "result": json.loads(row[3])
            }
            for row in rows
        ]
