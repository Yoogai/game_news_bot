from __future__ import annotations

from html import escape
from typing import Mapping, Any

from aiogram import Bot
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from game_news_bot.content.sources import SOURCES
from game_news_bot.domain.classifier import category_label


def build_news_link_keyboard(url: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[[InlineKeyboardButton(text="Открыть новость", url=url)]]
    )


def render_news_message(row: Mapping[str, Any]) -> str:
    source_title = SOURCES[row["source_code"]].title
    return (
        f"Свежий материал — {escape(source_title)}\n\n"
        f"<b>{escape(row['title'])}</b>\n"
        f"{escape(category_label(row['category']))}"
    )


async def send_news_message(bot: Bot, chat_id: int, row: Mapping[str, Any]) -> None:
    text = render_news_message(row)
    reply_markup = build_news_link_keyboard(row["url"])

    if row.get("image_url"):
        try:
            await bot.send_photo(
                chat_id=chat_id,
                photo=row["image_url"],
                caption=text,
                parse_mode="HTML",
                reply_markup=reply_markup,
            )
            return
        except Exception:
            pass

    await bot.send_message(
        chat_id=chat_id,
        text=text,
        parse_mode="HTML",
        disable_web_page_preview=False,
        reply_markup=reply_markup,
    )
