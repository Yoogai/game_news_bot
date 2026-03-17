from __future__ import annotations

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup

BTN_LATEST = '📰 Лента'
BTN_RELEASES = '🔥 Релизы'
BTN_SOURCES = '🎮 Источники'
BTN_SUBSCRIPTIONS = '⭐ Мои подписки'
BTN_SUBSCRIBE = '🔔 Подписаться'
BTN_UNSUBSCRIBE = '🔕 Отписаться'
BTN_HELP = '❓ Помощь'


def main_menu_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_LATEST), KeyboardButton(text=BTN_RELEASES)],
            [KeyboardButton(text=BTN_SOURCES), KeyboardButton(text=BTN_SUBSCRIPTIONS)],
            [KeyboardButton(text=BTN_SUBSCRIBE), KeyboardButton(text=BTN_UNSUBSCRIBE)],
            [KeyboardButton(text=BTN_HELP)],
        ],
        resize_keyboard=True,
        input_field_placeholder='Выберите действие',
    )
