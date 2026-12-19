import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "login_db.sqlite3"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                full_name TEXT NOT NULL
            )
        """)
        cursor.execute(
            """
            INSERT OR IGNORE INTO users (username, password, full_name)
            VALUES (?, ?, ?)
            """,
            ("admin", "123456", "System Admin"),
        )
        conn.commit()


def authenticate_user(username: str, password: str) -> dict | None:
    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, username, full_name
            FROM users
            WHERE username = ? AND password = ?
            """,
            (username, password),
        )
        row = cursor.fetchone()
        return dict(row) if row else None


def create_user(username: str, password: str, full_name: str) -> dict | None:
    try:
        with get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO users (username, password, full_name)
                VALUES (?, ?, ?)
                """,
                (username, password, full_name),
            )
            conn.commit()
            return {
                "id": cursor.lastrowid,
                "username": username,
                "full_name": full_name,
            }
    except sqlite3.IntegrityError:
        return None