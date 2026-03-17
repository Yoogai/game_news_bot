from __future__ import annotations

from aiogram import F, Router
from aiogram.types import Message

from game_news_bot.telegram.keyboards.reply import main_menu_keyboard


def build_fallback_router() -> Router:
    router = Router(name='fallback')

    @router.message(F.text)
    async def fallback_text(message: Message) -> None:
        await message.answer(
            'Пока я понимаю команды /sources, /subscribe, /unsubscribe, /my, /latest, /help.\n'
            'Для обычного использования удобнее кнопки внизу экрана.',
            reply_markup=main_menu_keyboard(),
        )

    return router
