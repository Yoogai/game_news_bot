from __future__ import annotations

from game_news_bot.storage.repositories.subscriptions import SubscriptionsRepository
from game_news_bot.storage.repositories.users import UsersRepository


class SubscriptionService:
    def __init__(self, users: UsersRepository, subscriptions: SubscriptionsRepository) -> None:
        self.users = users
        self.subscriptions = subscriptions

    def subscribe(self, telegram_id: int, username: str | None, first_name: str | None, source_code: str, mode: str) -> bool:
        self.users.upsert(telegram_id=telegram_id, username=username, first_name=first_name)
        return self.subscriptions.subscribe(telegram_id=telegram_id, source_code=source_code, mode=mode)

    def unsubscribe_source(self, telegram_id: int, source_code: str) -> bool:
        return self.subscriptions.unsubscribe_source(telegram_id=telegram_id, source_code=source_code)

    def list_user_subscriptions(self, telegram_id: int):
        return self.subscriptions.list_user(telegram_id)
