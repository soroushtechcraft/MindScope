from pathlib import Path
import sqlite3

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_PATH = PROJECT_ROOT / "mindscope.db"


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    with get_connection() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS focus_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                duration_minutes INTEGER NOT NULL CHECK(duration_minutes > 0),
                focus_score INTEGER NOT NULL CHECK(focus_score BETWEEN 1 AND 10),
                distractions INTEGER NOT NULL CHECK(distractions >= 0),
                context TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS memory_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                language TEXT NOT NULL DEFAULT 'en',
                total_words INTEGER NOT NULL CHECK(total_words > 0),
                recalled_words INTEGER NOT NULL CHECK(recalled_words BETWEEN 0 AND total_words),
                accuracy REAL NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
