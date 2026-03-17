from __future__ import annotations

from game_news_bot.storage.sqlite import SQLiteDatabase


class SubscriptionsRepository:
    def __init__(self, database: SQLiteDatabase) -> None:
        self.database = database

    def subscribe(self, telegram_id: int, source_code: str, mode: str) -> bool:
        with self.database.connect() as connection:
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO subscriptions (telegram_id, source_code, mode)
                VALUES (?, ?, ?)
                """,
                (telegram_id, source_code, mode),
            )
            connection.commit()
            return cursor.rowcount > 0

    def unsubscribe_source(self, telegram_id: int, source_code: str) -> bool:
        with self.database.connect() as connection:
            cursor = connection.execute(
                """
                DELETE FROM subscriptions
                WHERE telegram_id = ? AND source_code = ?
                """,
                (telegram_id, source_code),
            )
            connection.commit()
            return cursor.rowcount > 0

    def list_user(self, telegram_id: int):
        with self.database.connect() as connection:
            rows = connection.execute(
                """
                SELECT s.source_code, s.mode, s.created_at, src.title
                FROM subscriptions s
                JOIN sources src ON src.code = s.source_code
                WHERE s.telegram_id = ?
                ORDER BY s.source_code, s.mode
                """,
                (telegram_id,),
            ).fetchall()
            return rows

    def list_for_source(self, source_code: str):
        with self.database.connect() as connection:
            rows = connection.execute(
                """
                SELECT s.telegram_id, s.mode
                FROM subscriptions s
                JOIN users u ON u.telegram_id = s.telegram_id
                WHERE s.source_code = ? AND u.is_active = 1
                ORDER BY s.telegram_id
                """,
                (source_code,),
            ).fetchall()
            return rows
