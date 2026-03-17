from __future__ import annotations

import re
from datetime import datetime
from html import escape

from game_news_bot.content.sources import DEFAULT_SOURCE_CODE, MODE_LABELS, SOURCES
from game_news_bot.domain.classifier import category_label


def parse_subscribe_args(text: str) -> tuple[str | None, str]:
    parts = text.split()
    if len(parts) < 2:
        return None, 'novelties'
    source_code = parts[1].strip().lower()
    mode = 'novelties'
    if len(parts) >= 3 and parts[2].strip().lower() in MODE_LABELS:
        mode = parts[2].strip().lower()
    return source_code, mode


def parse_latest_args(text: str, default_source_code: str = DEFAULT_SOURCE_CODE) -> tuple[str, str]:
    parts = text.split()
    source_code = default_source_code
    mode = 'novelties'
    if len(parts) >= 2 and parts[1].strip().lower() in SOURCES:
        source_code = parts[1].strip().lower()
    if len(parts) >= 3 and parts[2].strip().lower() in MODE_LABELS:
        mode = parts[2].strip().lower()
    return source_code, mode


def render_sources_text(bot_name: str) -> str:
    lines = [f'<b>{escape(bot_name)}</b>', '', 'Доступные источники:']
    for code, source in SOURCES.items():
        if not source.enabled:
            continue
        lines.append(f'— <b><code>{escape(source.title)}</code></b> (<code>{code}</code>)')
    lines.extend(
        [
            '',
            'Режимы подписки:',
            '— <code>all</code> — всё',
            '— <code>novelties</code> — только новинки',
            '— <code>releases</code> — релизы и даты',
            '',
            'Примеры:',
            '— <code>/subscribe ixbt</code>',
            '— <code>/subscribe stopgame releases</code>',
            '— <code>/latest goha novelties</code>',
        ]
    )
    return '\n'.join(lines)


def render_subscriptions_text(rows) -> str:
    if not rows:
        return 'У вас пока нет подписок.'
    lines = ['<b>Ваши подписки:</b>']
    for row in rows:
        lines.append(
            f"— <b>{escape(row['title'])}</b> (<code>{escape(row['source_code'])}</code>) "
            f"[{escape(MODE_LABELS.get(row['mode'], row['mode']))}]"
        )
    return '\n'.join(lines)


def render_latest_text(source_code: str, mode: str, items: list[dict], checked_at: datetime) -> str:
    source = SOURCES[source_code]
    lines = [
        f'<b>Последние новости: {escape(source.title)}</b>',
        f'<i>Режим: {escape(MODE_LABELS[mode])}</i>',
        '',
    ]
    if not items:
        lines.append('Ничего не найдено.')
    else:
        for index, item in enumerate(items, start=1):
            lines.append(f"{index}. {escape(item['title'])}")
            lines.append(f"   — {escape(category_label(item['category']))}")
    lines.extend(['', f"<i>Проверено: {escape(checked_at.strftime('%Y-%m-%d %H:%M:%S'))}</i>"])
    return '\n'.join(lines)


def extract_titles_from_latest_message(text: str) -> list[str]:
    titles: list[str] = []
    for line in text.splitlines():
        match = re.match(r'^\d+\.\s+(.+)$', line.strip())
        if match:
            titles.append(match.group(1).strip())
    return titles
