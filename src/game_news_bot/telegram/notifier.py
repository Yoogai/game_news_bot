from __future__ import annotations

from html import escape

from aiogram import Bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from game_news_bot.content.sources import SOURCES
from game_news_bot.domain.classifier import category_label


def build_news_link_keyboard(url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text='Открыть новость', url=url)]]
    )


async def send_news_message(bot: Bot, chat_id: int, row) -> None:
    source_title = SOURCES[row['source_code']].title
    text = (
        f"<b>Новая новость: {escape(source_title)}</b>\n\n"
        f"<a href=\"{escape(row['url'])}\">{escape(row['title'])}</a>\n"
        f"<i>{escape(category_label(row['category']))}</i>"
    )

    if row['image_url']:
        try:
            await bot.send_photo(
                chat_id=chat_id,
                photo=row['image_url'],
                caption=text,
                parse_mode='HTML',
                reply_markup=build_news_link_keyboard(row['url']),
            )
            return
        except Exception:
            pass

    await bot.send_message(
        chat_id=chat_id,
        text=text,
        parse_mode='HTML',
        disable_web_page_preview=False,
        reply_markup=build_news_link_keyboard(row['url']),
    )
