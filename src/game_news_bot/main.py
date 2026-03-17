from __future__ import annotations

import asyncio
import contextlib
import logging

from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from game_news_bot.config import load_settings
from game_news_bot.logging_setup import configure_logging
from game_news_bot.services.container import ServiceContainer
from game_news_bot.services.news import NewsService
from game_news_bot.services.polling import PollingService
from game_news_bot.services.subscriptions import SubscriptionService
from game_news_bot.storage.repositories.deliveries import DeliveriesRepository
from game_news_bot.storage.repositories.news import NewsRepository
from game_news_bot.storage.repositories.source_state import SourceStateRepository
from game_news_bot.storage.repositories.subscriptions import SubscriptionsRepository
from game_news_bot.storage.repositories.users import UsersRepository
from game_news_bot.storage.schema import init_database
from game_news_bot.storage.sqlite import SQLiteDatabase
from game_news_bot.telegram.notifier import send_news_message
from game_news_bot.telegram.routers.fallback import build_fallback_router
from game_news_bot.telegram.routers.general import build_general_router
from game_news_bot.telegram.routers.latest import build_latest_router
from game_news_bot.telegram.routers.sources import build_sources_router
from game_news_bot.telegram.routers.subscriptions import build_subscriptions_router

logger = logging.getLogger(__name__)


async def _set_bot_commands(bot: Bot) -> None:
    await bot.set_my_commands([
        BotCommand(command='start', description='Запуск бота'),
        BotCommand(command='sources', description='Показать источники'),
        BotCommand(command='latest', description='Последние новости'),
        BotCommand(command='subscribe', description='Подписаться на источник'),
        BotCommand(command='unsubscribe', description='Отписаться от источника'),
        BotCommand(command='my', description='Мои подписки'),
        BotCommand(command='help', description='Помощь'),
    ])


def build_services() -> ServiceContainer:
    settings = load_settings()
    database = SQLiteDatabase(settings.database_path)
    init_database(database)
    users_repository = UsersRepository(database)
    subscriptions_repository = SubscriptionsRepository(database)
    news_repository = NewsRepository(database)
    deliveries_repository = DeliveriesRepository(database)
    source_state_repository = SourceStateRepository(database)
    subscriptions_service = SubscriptionService(users=users_repository, subscriptions=subscriptions_repository)
    news_service = NewsService(
        news_repository=news_repository,
        deliveries_repository=deliveries_repository,
        subscriptions_repository=subscriptions_repository,
        users_repository=users_repository,
        source_state_repository=source_state_repository,
    )
    polling_service = PollingService(
        news_service=news_service,
        notifier=send_news_message,
        check_interval_seconds=settings.check_interval_seconds,
        latest_fetch_limit=settings.latest_fetch_limit,
    )
    return ServiceContainer(subscriptions=subscriptions_service, news=news_service, polling=polling_service)


def build_dispatcher(settings, services: ServiceContainer) -> Dispatcher:
    dispatcher = Dispatcher()
    dispatcher.include_router(build_general_router(settings))
    dispatcher.include_router(build_sources_router(settings))
    dispatcher.include_router(build_latest_router(settings, services))
    dispatcher.include_router(build_subscriptions_router(services))
    dispatcher.include_router(build_fallback_router())
    return dispatcher


async def main() -> None:
    settings = load_settings()
    services = build_services()
    bot = Bot(token=settings.bot_token)
    dispatcher = build_dispatcher(settings, services)
    me = await bot.get_me()
    logger.info('Bot started: @%s', me.username)
    await _set_bot_commands(bot)
    polling_task = asyncio.create_task(services.polling.run_forever(bot))
    try:
        await dispatcher.start_polling(bot)
    finally:
        polling_task.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await polling_task


def run() -> None:
    settings = load_settings()
    configure_logging(settings.log_level)
    asyncio.run(main())


if __name__ == '__main__':
    run()
