from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable

from aiogram import Bot

from game_news_bot.content.sources import SOURCES
from game_news_bot.services.news import NewsService

logger = logging.getLogger(__name__)
Notifier = Callable[[Bot, int, object], Awaitable[None]]


class PollingService:
    def __init__(self, news_service: NewsService, notifier: Notifier, check_interval_seconds: int, latest_fetch_limit: int) -> None:
        self.news_service = news_service
        self.notifier = notifier
        self.check_interval_seconds = check_interval_seconds
        self.latest_fetch_limit = latest_fetch_limit

    async def run_forever(self, bot: Bot) -> None:
        while True:
            for source_code, source in SOURCES.items():
                if not source.enabled:
                    continue
                try:
                    await self.news_service.poll_source_and_store(bot, source_code, self.latest_fetch_limit, self.notifier)
                except Exception as exc:
                    self.news_service.source_state_repository.record_error(source_code, str(exc))
                    logger.exception('Polling error for %s: %s', source_code, exc)
                await asyncio.sleep(1)
            await asyncio.sleep(self.check_interval_seconds)
