from __future__ import annotations

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

from game_news_bot.content.sources import MODE_LABELS, SOURCES
from game_news_bot.services.container import ServiceContainer
from game_news_bot.telegram.callbacks import FlowModeCallback, FlowSourceCallback, SimpleActionCallback, SubscribeCallback, UnsubscribeCallback
from game_news_bot.telegram.keyboards.inline import mode_picker_keyboard, source_picker_keyboard
from game_news_bot.telegram.keyboards.reply import BTN_SUBSCRIBE, BTN_SUBSCRIPTIONS, BTN_UNSUBSCRIBE, main_menu_keyboard
from game_news_bot.telegram.presenters import parse_subscribe_args, render_subscriptions_text


def build_subscriptions_router(services: ServiceContainer) -> Router:
    router = Router(name='subscriptions')

    @router.message(Command('my'))
    @router.message(F.text == BTN_SUBSCRIPTIONS)
    async def cmd_my(message: Message) -> None:
        rows = services.subscriptions.list_user_subscriptions(message.from_user.id)
        await message.answer(render_subscriptions_text(rows), parse_mode='HTML', reply_markup=main_menu_keyboard())

    @router.message(Command('subscribe'))
    async def cmd_subscribe(message: Message) -> None:
        source_code, mode = parse_subscribe_args(message.text or '')
        if not source_code:
            await message.answer('Выберите источник для подписки:', reply_markup=source_picker_keyboard(flow='subscribe'))
            return
        if source_code not in SOURCES:
            await message.answer('Неизвестный источник. Используйте /sources')
            return
        created = services.subscriptions.subscribe(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            source_code=source_code,
            mode=mode,
        )
        source_title = SOURCES[source_code].title
        if created:
            await message.answer(f'Вы успешно подписаны на {source_title} в режиме «{MODE_LABELS[mode]}».')
        else:
            await message.answer(f'Такая подписка уже существует: {source_title} / {MODE_LABELS[mode]}.')

    @router.message(F.text == BTN_SUBSCRIBE)
    async def btn_subscribe(message: Message) -> None:
        await message.answer('Выберите источник для подписки:', reply_markup=source_picker_keyboard(flow='subscribe'))

    @router.message(Command('unsubscribe'))
    async def cmd_unsubscribe(message: Message) -> None:
        parts = (message.text or '').split()
        if len(parts) < 2:
            await message.answer('Выберите источник для отписки:', reply_markup=source_picker_keyboard(flow='unsubscribe'))
            return
        source_code = parts[1].strip().lower()
        if source_code not in SOURCES:
            await message.answer('Неизвестный источник. Используйте /sources')
            return
        removed = services.subscriptions.unsubscribe_source(message.from_user.id, source_code)
        if removed:
            await message.answer(f'Подписки на {SOURCES[source_code].title} удалены.')
        else:
            await message.answer('У вас не было подписок на этот источник.')

    @router.message(F.text == BTN_UNSUBSCRIBE)
    async def btn_unsubscribe(message: Message) -> None:
        await message.answer('Выберите источник для отписки:', reply_markup=source_picker_keyboard(flow='unsubscribe'))

    @router.callback_query(FlowSourceCallback.filter(F.flow == 'subscribe'))
    async def cb_subscribe_source(callback: CallbackQuery, callback_data: FlowSourceCallback) -> None:
        if callback.message:
            await callback.message.edit_text(
                f'Источник: {SOURCES[callback_data.source_code].title}\nВыберите режим подписки:',
                reply_markup=mode_picker_keyboard(flow='subscribe', source_code=callback_data.source_code),
            )
        await callback.answer()

    @router.callback_query(FlowModeCallback.filter(F.flow == 'subscribe'))
    async def cb_subscribe_mode(callback: CallbackQuery, callback_data: FlowModeCallback) -> None:
        created = services.subscriptions.subscribe(
            telegram_id=callback.from_user.id,
            username=callback.from_user.username,
            first_name=callback.from_user.first_name,
            source_code=callback_data.source_code,
            mode=callback_data.mode,
        )
        source_title = SOURCES[callback_data.source_code].title
        text = (
            f'Готово: подписка на {source_title} в режиме «{MODE_LABELS[callback_data.mode]}».'
            if created
            else f'Подписка уже существует: {source_title} / {MODE_LABELS[callback_data.mode]}.'
        )
        if callback.message:
            await callback.message.edit_text(text)
        await callback.answer('Сохранено', show_alert=False)

    @router.callback_query(SubscribeCallback.filter())
    async def cb_quick_subscribe(callback: CallbackQuery, callback_data: SubscribeCallback) -> None:
        created = services.subscriptions.subscribe(
            telegram_id=callback.from_user.id,
            username=callback.from_user.username,
            first_name=callback.from_user.first_name,
            source_code=callback_data.source_code,
            mode=callback_data.mode,
        )
        source_title = SOURCES[callback_data.source_code].title
        text = f'Вы подписаны на {source_title}' if created else f'Подписка уже есть: {source_title}'
        await callback.answer(text, show_alert=False)

    @router.callback_query(FlowSourceCallback.filter(F.flow == 'unsubscribe'))
    @router.callback_query(UnsubscribeCallback.filter())
    async def cb_unsubscribe(callback: CallbackQuery, callback_data) -> None:
        source_code = callback_data.source_code
        removed = services.subscriptions.unsubscribe_source(callback.from_user.id, source_code)
        text = f'Подписки на {SOURCES[source_code].title} удалены.' if removed else 'У вас не было подписок на этот источник.'
        if callback.message:
            await callback.message.edit_text(text)
        await callback.answer('Готово', show_alert=False)

    @router.callback_query(SimpleActionCallback.filter(F.name == 'my_subscriptions'))
    async def cb_my_subscriptions(callback: CallbackQuery) -> None:
        rows = services.subscriptions.list_user_subscriptions(callback.from_user.id)
        if callback.message:
            await callback.message.answer(render_subscriptions_text(rows), parse_mode='HTML', reply_markup=main_menu_keyboard())
        await callback.answer('Показал ваши подписки', show_alert=False)

    return router
