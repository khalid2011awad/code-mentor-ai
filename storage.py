import sqlite3
from datetime import datetime

DB_PATH = "errors_history.db"


def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS error_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                error_type TEXT NOT NULL,
                line_number INTEGER,
                error_message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def log_error(error_type: str, line_number: int | None, error_message: str) -> None:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT INTO error_logs (error_type, line_number, error_message, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (error_type, line_number, error_message, datetime.now().isoformat(timespec="seconds")),
        )
        conn.commit()


def get_error_counts() -> list[tuple[str, int]]:
    init_db()
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            """
            SELECT error_type, COUNT(*) as total
            FROM error_logs
            GROUP BY error_type
            ORDER BY total DESC
            """
        )
        return cursor.fetchall()