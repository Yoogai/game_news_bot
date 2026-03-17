from __future__ import annotations

from game_news_bot.content.sources import SOURCES
from game_news_bot.storage.sqlite import SQLiteDatabase

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    telegram_id INTEGER PRIMARY KEY,
    username TEXT,
    first_name TEXT,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS sources (
    code TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    base_url TEXT NOT NULL,
    kind TEXT NOT NULL,
    is_enabled INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS subscriptions (
    telegram_id INTEGER NOT NULL,
    source_code TEXT NOT NULL,
    mode TEXT NOT NULL DEFAULT 'novelties',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (telegram_id, source_code, mode),
    FOREIGN KEY (telegram_id) REFERENCES users(telegram_id) ON DELETE CASCADE,
    FOREIGN KEY (source_code) REFERENCES sources(code) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS news_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_code TEXT NOT NULL,
    external_id TEXT,
    url TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    summary TEXT,
    image_url TEXT,
    raw_tags TEXT,
    category TEXT NOT NULL DEFAULT 'other',
    is_novelty INTEGER NOT NULL DEFAULT 0,
    match_reason TEXT,
    status TEXT NOT NULL DEFAULT 'new',
    published_at TEXT,
    discovered_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (source_code) REFERENCES sources(code) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS deliveries (
    telegram_id INTEGER NOT NULL,
    news_id INTEGER NOT NULL,
    sent_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    delivery_status TEXT NOT NULL DEFAULT 'sent',
    PRIMARY KEY (telegram_id, news_id),
    FOREIGN KEY (telegram_id) REFERENCES users(telegram_id) ON DELETE CASCADE,
    FOREIGN KEY (news_id) REFERENCES news_items(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS source_state (
    source_code TEXT PRIMARY KEY,
    last_checked_at TEXT,
    last_success_at TEXT,
    last_error TEXT,
    last_seen_url TEXT,
    last_seen_published_at TEXT,
    FOREIGN KEY (source_code) REFERENCES sources(code) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_news_source_discovered ON news_items(source_code, discovered_at DESC);
CREATE INDEX IF NOT EXISTS idx_news_source_published ON news_items(source_code, published_at DESC);
CREATE INDEX IF NOT EXISTS idx_news_novelty ON news_items(category, is_novelty);
CREATE INDEX IF NOT EXISTS idx_subscriptions_source_mode ON subscriptions(source_code, mode);
CREATE INDEX IF NOT EXISTS idx_deliveries_sent_at ON deliveries(telegram_id, sent_at DESC);
"""


def init_database(database: SQLiteDatabase) -> None:
    with database.connect() as connection:
        connection.executescript(SCHEMA_SQL)
        for source in SOURCES.values():
            connection.execute(
                """
                INSERT INTO sources (code, title, base_url, kind, is_enabled)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(code) DO UPDATE SET
                    title = excluded.title,
                    base_url = excluded.base_url,
                    kind = excluded.kind,
                    is_enabled = excluded.is_enabled
                """,
                (source.code, source.title, source.base_url, source.kind, int(source.enabled)),
            )
        connection.commit()
