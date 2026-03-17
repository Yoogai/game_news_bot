from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from game_news_bot.config import Settings
from game_news_bot.telegram.keyboards.inline import source_picker_keyboard
from game_news_bot.telegram.keyboards.reply import BTN_SOURCES, main_menu_keyboard
from game_news_bot.telegram.presenters import render_sources_text


def build_sources_router(settings: Settings) -> Router:
    router = Router(name='sources')

    @router.message(Command('sources'))
    @router.message(F.text == BTN_SOURCES)
    async def cmd_sources(message: Message) -> None:
        await message.answer(
            render_sources_text(settings.bot_name),
            parse_mode='HTML',
            reply_markup=main_menu_keyboard(),
        )
        await message.answer('Быстрые действия:', reply_markup=source_picker_keyboard(flow='latest'))

    return router
