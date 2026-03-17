from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable

from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError

from game_news_bot.content.providers import fetch_source_items
from game_news_bot.content.sources import SOURCES
from game_news_bot.domain.classifier import classify_news, mode_matches
from game_news_bot.storage.repositories.deliveries import DeliveriesRepository
from game_news_bot.storage.repositories.news import NewsRepository
from game_news_bot.storage.repositories.source_state import SourceStateRepository
from game_news_bot.storage.repositories.subscriptions import SubscriptionsRepository
from game_news_bot.storage.repositories.users import UsersRepository

logger = logging.getLogger(__name__)
Notifier = Callable[[Bot, int, object], Awaitable[None]]


class NewsService:
    def __init__(self, news_repository: NewsRepository, deliveries_repository: DeliveriesRepository, subscriptions_repository: SubscriptionsRepository, users_repository: UsersRepository, source_state_repository: SourceStateRepository) -> None:
        self.news_repository = news_repository
        self.deliveries_repository = deliveries_repository
        self.subscriptions_repository = subscriptions_repository
        self.users_repository = users_repository
        self.source_state_repository = source_state_repository

    async def fetch_classified_items(self, source_code: str, limit: int, mode: str) -> list[dict]:
        cached = self.news_repository.latest(source_code, mode, limit)
        if len(cached) >= limit:
            return [dict(row) for row in cached]

        raw_items = await asyncio.to_thread(fetch_source_items, source_code, limit * 2)
        prepared: list[dict] = []
        for item in raw_items:
            meta = classify_news(title=item['title'], summary=item.get('summary', ''), tags=item.get('tags', []), url=item['url'])
            prepared.append({**item, **meta})
        filtered = [item for item in prepared if mode_matches(item['category'], item['is_novelty'], mode)]
        return filtered[:limit]

    async def deliver_news_to_subscribers(self, bot: Bot, news_id: int, notifier: Notifier) -> None:
        row = self.news_repository.get(news_id)
        subscriptions = self.subscriptions_repository.list_for_source(row['source_code'])
        for subscription in subscriptions:
            telegram_id = int(subscription['telegram_id'])
            mode = subscription['mode']
            if not mode_matches(row['category'], row['is_novelty'], mode):
                continue
            if self.deliveries_repository.exists(telegram_id, news_id):
                continue
            try:
                await notifier(bot, telegram_id, row)
                self.deliveries_repository.mark(telegram_id, news_id, 'sent')
                await asyncio.sleep(0.1)
            except TelegramForbiddenError:
                self.users_repository.set_inactive(telegram_id)
            except Exception as exc:
                logger.exception('Failed to deliver news %s to user %s: %s', news_id, telegram_id, exc)

    async def poll_source_and_store(self, bot: Bot, source_code: str, limit: int, notifier: Notifier) -> None:
        existing_count = self.news_repository.count_by_source(source_code)
        raw_items = await asyncio.to_thread(fetch_source_items, source_code, limit)
        inserted_ids: list[int] = []
        for item in reversed(raw_items):
            meta = classify_news(title=item['title'], summary=item.get('summary', ''), tags=item.get('tags', []), url=item['url'])
            inserted, news_id = self.news_repository.save({
                'source_code': source_code,
                'url': item['url'],
                'title': item['title'],
                'summary': item.get('summary', ''),
                'image_url': item.get('image_url'),
                'tags': item.get('tags', []),
                'published_at': item.get('published_at'),
                'category': meta['category'],
                'is_novelty': meta['is_novelty'],
                'match_reason': meta['match_reason'],
                'status': 'new',
            })
            if inserted:
                inserted_ids.append(news_id)
        if raw_items:
            self.source_state_repository.record_success(source_code=source_code, last_seen_url=raw_items[0]['url'], last_seen_published_at=raw_items[0].get('published_at'))
        else:
            self.source_state_repository.record_success(source_code=source_code)
        if existing_count == 0:
            logger.info('Bootstrap for %s finished: %s items saved without delivery', source_code, len(inserted_ids))
            return
        for news_id in inserted_ids:
            await self.deliver_news_to_subscribers(bot, news_id, notifier)
