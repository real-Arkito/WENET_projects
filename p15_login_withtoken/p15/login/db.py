import sqlite3
from pathlib import Path


class DatabaseManager:
    def __init__(self, db_path: Path | str | None = None):
        if db_path is None:
            base_dir = Path(__file__).resolve().parent.parent
            self.db_path = base_dir / "login_db.sqlite3"
        else:
            self.db_path = Path(db_path)
        self.init_db()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self) -> None:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE COLLATE NOCASE NOT NULL,
                    password TEXT NOT NULL,
                    full_name TEXT NOT NULL,
                    token TEXT
                )
            """)
            cursor.execute("PRAGMA table_info(users)")
            columns = [row["name"] for row in cursor.fetchall()]
            if "token" not in columns:
                cursor.execute("ALTER TABLE users ADD COLUMN token TEXT")
            cursor.execute(
                """
                INSERT OR IGNORE INTO users (username, password, full_name)
                VALUES (?, ?, ?)
                """,
                ("admin", "123456", "System Admin"),
            )
            conn.commit()

    def create_user(self, username: str, password: str, full_name: str) -> dict | None:
        normalized_username = username.strip().lower()
        clean_full_name = full_name.strip()
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    """
                    SELECT id
                    FROM users
                    WHERE LOWER(username) = ?
                    """,
                    (normalized_username,),
                )
                if cursor.fetchone():
                    return None
                cursor.execute(
                    """
                    INSERT INTO users (username, password, full_name)
                    VALUES (?, ?, ?)
                    """,
                    (normalized_username, password, clean_full_name),
                )
                conn.commit()
                return {
                    "id": cursor.lastrowid,
                    "username": normalized_username,
                    "full_name": clean_full_name,
                }
        except sqlite3.IntegrityError:
            return None

    def authenticate_user(self, username: str, password: str) -> dict | None:
        normalized_username = username.strip().lower()
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, username, full_name
                FROM users
                WHERE LOWER(username) = ? AND password = ?
                """,
                (normalized_username, password),
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def update_user_token(self, user_id: int, token: str) -> None:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE users
                SET token = ?
                WHERE id = ?
                """,
                (token, user_id),
            )
            conn.commit()

    def get_user_by_token(self, token: str) -> dict | None:
        if not token:
            return None
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, username, full_name
                FROM users
                WHERE token = ?
                """,
                (token,),
            )
            row = cursor.fetchone()
            return dict(row) if row else None