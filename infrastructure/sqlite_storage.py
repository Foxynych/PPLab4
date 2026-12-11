"""Хранилище пользовательских настроек на SQLite."""

import sqlite3
from pathlib import Path
from typing import Optional


class UserSettingsStorage:
    def __init__(self, db_path: Path):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS user_settings (
                    user_id INTEGER PRIMARY KEY,
                    favorite_country TEXT,
                    preferred_region TEXT
                )
                """
            )
            conn.commit()

    def save_favorite(self, user_id: int, country: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO user_settings (user_id, favorite_country)
                VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE
                    SET favorite_country = excluded.favorite_country
                """,
                (user_id, country),
            )
            conn.commit()

    def get_favorite(self, user_id: int) -> Optional[str]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT favorite_country FROM user_settings WHERE user_id = ?",
                (user_id,),
            ).fetchone()
        return row["favorite_country"] if row else None

    def save_region(self, user_id: int, region: str) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO user_settings (user_id, preferred_region)
                VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE
                    SET preferred_region = excluded.preferred_region
                """,
                (user_id, region),
            )
            conn.commit()

    def get_region(self, user_id: int) -> Optional[str]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT preferred_region FROM user_settings WHERE user_id = ?",
                (user_id,),
            ).fetchone()
        return row["preferred_region"] if row else None
