from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from game_news_bot.content.sources import MODE_LABELS, SOURCES
from game_news_bot.telegram.callbacks import FlowModeCallback, FlowSourceCallback, LatestRefreshCallback, SimpleActionCallback, SubscribeCallback


def source_picker_keyboard(flow: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for source_code, source in SOURCES.items():
        if not source.enabled:
            continue
        builder.button(text=source.title, callback_data=FlowSourceCallback(flow=flow, source_code=source_code))
    builder.adjust(2)
    return builder.as_markup()


def mode_picker_keyboard(flow: str, source_code: str) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for mode, label in MODE_LABELS.items():
        builder.button(text=label, callback_data=FlowModeCallback(flow=flow, source_code=source_code, mode=mode))
    builder.adjust(1)
    return builder.as_markup()


def latest_keyboard(source_code: str, mode: str, items: list[dict]) -> InlineKeyboardMarkup:
    rows: list[list[InlineKeyboardButton]] = []
    for index, item in enumerate(items, start=1):
        rows.append([InlineKeyboardButton(text=f'Открыть {index}', url=item['url'])])
    rows.append([
        InlineKeyboardButton(text='Обновить', callback_data=LatestRefreshCallback(source_code=source_code, mode=mode).pack()),
        InlineKeyboardButton(text='🔔 Подписаться', callback_data=SubscribeCallback(source_code=source_code, mode='novelties').pack()),
    ])
    rows.append([InlineKeyboardButton(text='⭐ Мои подписки', callback_data=SimpleActionCallback(name='my_subscriptions').pack())])
    return InlineKeyboardMarkup(inline_keyboard=rows)
