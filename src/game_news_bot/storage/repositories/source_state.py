from __future__ import annotations

from game_news_bot.storage.sqlite import SQLiteDatabase


class SourceStateRepository:
    def __init__(self, database: SQLiteDatabase) -> None:
        self.database = database

    def record_success(self, source_code: str, last_seen_url: str | None = None, last_seen_published_at: str | None = None) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO source_state (
                    source_code, last_checked_at, last_success_at, last_error, last_seen_url, last_seen_published_at
                )
                VALUES (?, CURRENT_TIMESTAMP, CURRENT_TIMESTAMP, NULL, ?, ?)
                ON CONFLICT(source_code) DO UPDATE SET
                    last_checked_at = CURRENT_TIMESTAMP,
                    last_success_at = CURRENT_TIMESTAMP,
                    last_error = NULL,
                    last_seen_url = excluded.last_seen_url,
                    last_seen_published_at = excluded.last_seen_published_at
                """,
                (source_code, last_seen_url, last_seen_published_at),
            )
            connection.commit()

    def record_error(self, source_code: str, error_text: str) -> None:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO source_state (source_code, last_checked_at, last_error)
                VALUES (?, CURRENT_TIMESTAMP, ?)
                ON CONFLICT(source_code) DO UPDATE SET
                    last_checked_at = CURRENT_TIMESTAMP,
                    last_error = excluded.last_error
                """,
                (source_code, error_text[:1000]),
            )
            connection.commit()
