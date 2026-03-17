from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

from game_news_bot.config import Settings
from game_news_bot.telegram.keyboards.reply import BTN_HELP, main_menu_keyboard


def build_general_router(settings: Settings) -> Router:
    router = Router(name='general')

    @router.message(CommandStart())
    async def cmd_start(message: Message) -> None:
        text = (
            f'Здравствуйте. Я — {settings.bot_name}.\n\n'
            'Я умею показывать игровые новости, подписывать на источники,\n'
            'показывать релизы и автоматически рассылать новые записи.\n\n'
            'Для начала нажмите «🎮 Источники» или «📰 Лента».\n'
            'Команды тоже работают: /sources, /subscribe, /unsubscribe, /my, /latest, /help.'
        )
        await message.answer(text, reply_markup=main_menu_keyboard())

    @router.message(Command('help'))
    @router.message(F.text == BTN_HELP)
    async def cmd_help(message: Message) -> None:
        text = (
            'Команды:\n'
            '/start — запуск\n'
            '/help — помощь\n'
            '/sources — показать источники\n'
            '/latest [source] [mode] — последние новости\n'
            '/subscribe <source> [mode] — подписаться\n'
            '/unsubscribe <source> — отписаться\n'
            '/my — мои подписки\n\n'
            'Основной сценарий для пользователя — через кнопки внизу экрана.'
        )
        await message.answer(text, reply_markup=main_menu_keyboard())

    return router
