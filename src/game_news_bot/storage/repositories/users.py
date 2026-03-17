from __future__ import annotations

from game_news_bot.storage.sqlite import SQLiteDatabase


class UsersRepository:
    def __init__(self, database: SQLiteDatabase) -> None:
        self.database = database

    def upsert(self, telegram_id: int, username: str | None, first_name: str | None) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO users (telegram_id, username, first_name)
                VALUES (?, ?, ?)
                ON CONFLICT(telegram_id) DO UPDATE SET
                    username = excluded.username,
                    first_name = excluded.first_name,
                    updated_at = CURRENT_TIMESTAMP,
                    is_active = 1
                """,
                (telegram_id, username, first_name),
            )
            connection.commit()

    def set_inactive(self, telegram_id: int) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """
                UPDATE users
                SET is_active = 0,
                    updated_at = CURRENT_TIMESTAMP
                WHERE telegram_id = ?
                """,
                (telegram_id,),
            )
            connection.commit()
