import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone

DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "threat_intelligence.db"
)


class ThreatRepository:
    def __init__(self, db_path=DB_PATH):
        self.db_path = str(db_path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.initialize()

    @contextmanager
    def connect(self):
        conn = sqlite3.connect(self.db_path)
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self):
        with self.connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS kev (
                    cve_id TEXT PRIMARY KEY,
                    data_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS dependency_findings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    project_path TEXT NOT NULL,
                    package_name TEXT NOT NULL,
                    package_version TEXT NOT NULL,
                    ecosystem TEXT NOT NULL,
                    vulnerability_id TEXT NOT NULL,
                    severity TEXT,
                    is_kev INTEGER NOT NULL,
                    data_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)

    def save_kev(self, records):
        now = datetime.now(timezone.utc).isoformat()

        if isinstance(records, list):
            records = {
                record.get("cveID"): record
                for record in records
                if isinstance(record, dict) and record.get("cveID")
            }

        if not isinstance(records, dict):
            raise TypeError("records deve ser uma lista ou dicionário")

        with self.connect() as conn:
            for cve_id, record in records.items():
                conn.execute("""
                    INSERT INTO kev(cve_id, data_json, updated_at)
                    VALUES (?, ?, ?)
                    ON CONFLICT(cve_id) DO UPDATE SET
                        data_json=excluded.data_json,
                        updated_at=excluded.updated_at
                """, (cve_id, json.dumps(record), now))

    def get_kev_ids(self):
        with self.connect() as conn:
            return {
                row[0]
                for row in conn.execute("SELECT cve_id FROM kev").fetchall()
            }

    def save_findings(self, project_path, findings):
        now = datetime.now(timezone.utc).isoformat()

        with self.connect() as conn:
            for finding in findings:
                conn.execute("""
                    INSERT INTO dependency_findings (
                        project_path, package_name, package_version,
                        ecosystem, vulnerability_id, severity,
                        is_kev, data_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    str(project_path),
                    finding["package"],
                    finding["version"],
                    finding["ecosystem"],
                    finding["vulnerability_id"],
                    finding.get("severity"),
                    int(finding.get("is_kev", False)),
                    json.dumps(finding),
                    now
                ))
