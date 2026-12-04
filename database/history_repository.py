
from database.connection import get_connection


class HistoryRepository:

    def create_table(self):
        with get_connection() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)

    def save_message(self, role, content):
        with get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO messages (role, content)
                VALUES (?, ?)
                """,
                (role, content)
            )

            return cursor.lastrowid

    def get_messages(self):
        with get_connection() as connection:
            cursor = connection.execute("""
                SELECT id, role, content, created_at
                FROM messages
                ORDER BY id ASC
            """)

            return [dict(row) for row in cursor.fetchall()]

    def delete_message(self, message_id):
        with get_connection() as connection:
            connection.execute(
                "DELETE FROM messages WHERE id = ?",
                (message_id,)
            )

    def clear_history(self):
        with get_connection() as connection:
            connection.execute("DELETE FROM messages")
