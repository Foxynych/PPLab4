import sqlite3
from pathlib import Path

class UserSettingsStorage:
    def __init__(self, db_path: Path):
        self.conn = sqlite3.connect(db_path)
        self._init_db()

    def _init_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS user_settings (
                user_id INTEGER PRIMARY KEY,
                favorite_country TEXT,
                preferred_region TEXT
            )
        """)
        self.conn.commit()

    def save_favorite(self, user_id: int, country: str):
        self.conn.execute(
            "INSERT OR REPLACE INTO user_settings (user_id, favorite_country) VALUES (?, ?)",
            (user_id, country)
        )
        self.conn.commit()