from __future__ import annotations

from aiogram.filters.callback_data import CallbackData


class LatestRefreshCallback(CallbackData, prefix='latest'):
    source_code: str
    mode: str


class SubscribeCallback(CallbackData, prefix='sub'):
    source_code: str
    mode: str


class UnsubscribeCallback(CallbackData, prefix='unsub'):
    source_code: str


class FlowSourceCallback(CallbackData, prefix='flow_source'):
    flow: str
    source_code: str


class FlowModeCallback(CallbackData, prefix='flow_mode'):
    flow: str
    source_code: str
    mode: str


class SimpleActionCallback(CallbackData, prefix='action'):
    name: str
