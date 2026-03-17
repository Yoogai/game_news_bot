from __future__ import annotations

from game_news_bot.storage.sqlite import SQLiteDatabase


class DeliveriesRepository:
    def __init__(self, database: SQLiteDatabase) -> None:
        self.database = database

    def exists(self, telegram_id: int, news_id: int) -> bool:
        with self.database.connect() as connection:
            row = connection.execute(
                'SELECT 1 FROM deliveries WHERE telegram_id = ? AND news_id = ?',
                (telegram_id, news_id),
            ).fetchone()
            return row is not None

    def mark(self, telegram_id: int, news_id: int, status: str = 'sent') -> None:
        with self.database.connect() as connection:
            connection.execute(
                'INSERT OR IGNORE INTO deliveries (telegram_id, news_id, delivery_status) VALUES (?, ?, ?)',
                (telegram_id, news_id, status),
            )
            connection.commit()
