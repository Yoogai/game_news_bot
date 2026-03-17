from __future__ import annotations

import json
from typing import Any

from game_news_bot.domain.classifier import RELEASE_CATEGORIES
from game_news_bot.storage.sqlite import SQLiteDatabase


class NewsRepository:
    def __init__(self, database: SQLiteDatabase) -> None:
        self.database = database

    def count_by_source(self, source_code: str) -> int:
        with self.database.connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) AS cnt FROM news_items WHERE source_code = ?",
                (source_code,),
            ).fetchone()
            return int(row['cnt'])

    def save(self, payload: dict[str, Any]) -> tuple[bool, int]:
        with self.database.connect() as connection:
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO news_items (
                    source_code, external_id, url, title, summary, image_url,
                    raw_tags, category, is_novelty, match_reason, status, published_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload['source_code'], payload.get('external_id'), payload['url'], payload['title'],
                    payload.get('summary'), payload.get('image_url'),
                    json.dumps(payload.get('tags', []), ensure_ascii=False), payload['category'],
                    int(payload['is_novelty']), payload.get('match_reason', ''),
                    payload.get('status', 'new'), payload.get('published_at'),
                ),
            )
            connection.commit()
            if cursor.rowcount > 0:
                return True, int(cursor.lastrowid)
            row = connection.execute('SELECT id FROM news_items WHERE url = ?', (payload['url'],)).fetchone()
            return False, int(row['id'])

    def get(self, news_id: int):
        with self.database.connect() as connection:
            row = connection.execute('SELECT * FROM news_items WHERE id = ?', (news_id,)).fetchone()
            if row is None:
                raise ValueError(f'News item {news_id} not found')
            return row

    def latest(self, source_code: str, mode: str, limit: int = 5):
        conditions = ['source_code = ?']
        params: list[Any] = [source_code]
        if mode == 'novelties':
            conditions.append('is_novelty = 1')
        elif mode == 'releases':
            placeholders = ', '.join('?' for _ in RELEASE_CATEGORIES)
            conditions.append(f'category IN ({placeholders})')
            params.extend(sorted(RELEASE_CATEGORIES))
        params.append(limit)
        where_clause = ' AND '.join(conditions)
        with self.database.connect() as connection:
            rows = connection.execute(
                f"""
                SELECT *
                FROM news_items
                WHERE {where_clause}
                ORDER BY COALESCE(published_at, discovered_at) DESC, id DESC
                LIMIT ?
                """,
                params,
            ).fetchall()
            return rows
