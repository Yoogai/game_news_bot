from __future__ import annotations

from dataclasses import dataclass

from game_news_bot.services.news import NewsService
from game_news_bot.services.polling import PollingService
from game_news_bot.services.subscriptions import SubscriptionService


@dataclass(frozen=True)
class ServiceContainer:
    subscriptions: SubscriptionService
    news: NewsService
    polling: PollingService
