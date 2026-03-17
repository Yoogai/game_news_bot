from __future__ import annotations

import logging
from datetime import datetime

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from game_news_bot.config import Settings
from game_news_bot.content.sources import DEFAULT_SOURCE_CODE
from game_news_bot.services.container import ServiceContainer
from game_news_bot.telegram.callbacks import FlowModeCallback, FlowSourceCallback, LatestRefreshCallback
from game_news_bot.telegram.keyboards.inline import latest_keyboard, mode_picker_keyboard, source_picker_keyboard
from game_news_bot.telegram.keyboards.reply import BTN_LATEST, BTN_RELEASES
from game_news_bot.telegram.presenters import extract_titles_from_latest_message, parse_latest_args, render_latest_text

logger = logging.getLogger(__name__)


async def _send_latest(message: Message, services: ServiceContainer, source_code: str, mode: str) -> None:
    try:
        items = await services.news.fetch_classified_items(source_code, 5, mode)
    except Exception as exc:
        logger.exception('Latest fetch failed for %s: %s', source_code, exc)
        await message.answer('Не удалось получить новости. Попробуйте чуть позже.')
        return
    await message.answer(
        render_latest_text(source_code, mode, items, datetime.now()),
        parse_mode='HTML',
        disable_web_page_preview=True,
        reply_markup=latest_keyboard(source_code, mode, items),
    )


def build_latest_router(settings: Settings, services: ServiceContainer) -> Router:
    router = Router(name='latest')

    @router.message(Command('latest'))
    async def cmd_latest(message: Message) -> None:
        source_code, mode = parse_latest_args(message.text or '', DEFAULT_SOURCE_CODE)
        if (message.text or '').strip() == '/latest':
            await message.answer('Выберите источник для просмотра ленты:', reply_markup=source_picker_keyboard(flow='latest'))
            return
        await _send_latest(message, services, source_code, mode)

    @router.message(F.text == BTN_LATEST)
    async def btn_latest(message: Message) -> None:
        await message.answer('Выберите источник для просмотра ленты:', reply_markup=source_picker_keyboard(flow='latest'))

    @router.message(F.text == BTN_RELEASES)
    async def btn_releases(message: Message) -> None:
        await message.answer('Выберите источник для просмотра релизов и дат:', reply_markup=source_picker_keyboard(flow='quick_releases'))

    @router.callback_query(FlowSourceCallback.filter(F.flow == 'latest'))
    async def cb_latest_source(callback: CallbackQuery, callback_data: FlowSourceCallback) -> None:
        if callback.message:
            await callback.message.edit_text(
                f'Источник: {callback_data.source_code}\nВыберите режим:',
                reply_markup=mode_picker_keyboard(flow='latest', source_code=callback_data.source_code),
            )
        await callback.answer()

    @router.callback_query(FlowSourceCallback.filter(F.flow == 'quick_releases'))
    async def cb_latest_quick_releases(callback: CallbackQuery, callback_data: FlowSourceCallback) -> None:
        if not callback.message:
            await callback.answer()
            return
        try:
            items = await services.news.fetch_classified_items(callback_data.source_code, 5, 'releases')
        except Exception as exc:
            logger.exception('Quick releases failed for %s: %s', callback_data.source_code, exc)
            await callback.answer('Не удалось получить новости', show_alert=False)
            return
        await callback.message.edit_text(
            render_latest_text(callback_data.source_code, 'releases', items, datetime.now()),
            parse_mode='HTML',
            disable_web_page_preview=True,
            reply_markup=latest_keyboard(callback_data.source_code, 'releases', items),
        )
        await callback.answer('Готово', show_alert=False)

    @router.callback_query(FlowModeCallback.filter(F.flow == 'latest'))
    async def cb_latest_mode(callback: CallbackQuery, callback_data: FlowModeCallback) -> None:
        if not callback.message:
            await callback.answer()
            return
        try:
            items = await services.news.fetch_classified_items(callback_data.source_code, 5, callback_data.mode)
        except Exception as exc:
            logger.exception('Latest mode failed for %s: %s', callback_data.source_code, exc)
            await callback.answer('Не удалось получить новости', show_alert=False)
            return
        await callback.message.edit_text(
            render_latest_text(callback_data.source_code, callback_data.mode, items, datetime.now()),
            parse_mode='HTML',
            disable_web_page_preview=True,
            reply_markup=latest_keyboard(callback_data.source_code, callback_data.mode, items),
        )
        await callback.answer('Готово', show_alert=False)

    @router.callback_query(LatestRefreshCallback.filter())
    async def cb_latest_refresh(callback: CallbackQuery, callback_data: LatestRefreshCallback) -> None:
        if not callback.message:
            await callback.answer()
            return
        try:
            items = await services.news.fetch_classified_items(callback_data.source_code, 5, callback_data.mode)
        except Exception as exc:
            logger.exception('Latest refresh failed for %s: %s', callback_data.source_code, exc)
            await callback.answer('Ошибка обновления', show_alert=False)
            return
        old_titles = extract_titles_from_latest_message(callback.message.text or '')
        new_titles = [item['title'] for item in items]
        status_text = 'Обновлено' if old_titles != new_titles else 'Нет обновлений'
        await callback.message.edit_text(
            render_latest_text(callback_data.source_code, callback_data.mode, items, datetime.now()),
            parse_mode='HTML',
            disable_web_page_preview=True,
            reply_markup=latest_keyboard(callback_data.source_code, callback_data.mode, items),
        )
        await callback.answer(status_text, show_alert=False)

    return router
