from __future__ import annotations

import re
from typing import Iterable


CATEGORY_LABELS = {
    'announcement': 'анонс',
    'release_date': 'дата выхода',
    'release': 'релиз',
    'early_access': 'ранний доступ',
    'demo': 'демо / плейтест',
    'dlc': 'DLC / дополнение',
    'remaster_remake': 'ремастер / ремейк',
    'preorder': 'предзаказ',
    'industry': 'индустрия',
    'lawsuit': 'скандал / суд',
    'rumor': 'слух / утечка',
    'community': 'сообщество / моды',
    'other': 'прочее',
}

NOVELTY_CATEGORIES = {
    'announcement', 'release_date', 'release', 'early_access', 'demo', 'dlc', 'remaster_remake', 'preorder'
}
RELEASE_CATEGORIES = {'release_date', 'release', 'early_access', 'demo', 'preorder'}
PATCH_WORDS = ('патч', 'обновлен', 'апдейт', 'update', 'hotfix', 'фикс', 'исправлен', 'дорожн', 'roadmap')
RULES: list[tuple[str, tuple[str, ...]]] = [
    ('rumor', ('слух', 'утечк', 'rumor', 'leak', 'инсайдер')),
    ('lawsuit', ('в суд', 'иск', 'lawsuit', 'sued', 'скандал', 'расследован')),
    ('community', ('моддер', 'мод ', 'фанат', 'cosplay', 'коспле', 'мем')),
    ('demo', ('демо', 'demo', 'playtest', 'бета', 'beta test', 'тестирован')),
    ('early_access', ('ранний доступ', 'early access')),
    ('preorder', ('предзаказ', 'pre-order', 'preorder', 'wishlist')),
    ('remaster_remake', ('ремейк', 'ремастер', 'remake', 'remaster', 'переиздан')),
    ('dlc', ('dlc', 'дополнение', 'expansion', 'addon', 'add-on')),
    ('release_date', ('дата выхода', 'дату выхода', 'выйдет', 'launches on', 'release date', 'релиз состоится')),
    ('announcement', ('анонс', 'анонсировал', 'анонсировали', 'представили', 'показали новую игру', 'revealed', 'announced')),
    ('release', ('вышла', 'вышел', 'доступна', 'available now', 'out now', 'релиз')),
    ('industry', ('индустр', 'финансов', 'акци', 'гендиректор', 'ceo', 'выручк', 'продаж', 'штат', 'сотрудник')),
]


def _normalize_text(*parts: str) -> str:
    text = ' '.join(part for part in parts if part)
    text = text.lower().replace('ё', 'е')
    return re.sub(r'\s+', ' ', text).strip()


def _find_hits(text: str, needles: Iterable[str]) -> list[str]:
    return [needle for needle in needles if needle in text]


def classify_news(title: str, summary: str = '', tags: list[str] | None = None, url: str = '') -> dict:
    tags = tags or []
    text = _normalize_text(title, summary, ' '.join(tags), url)
    patch_hits = _find_hits(text, PATCH_WORDS)
    for category, needles in RULES:
        hits = _find_hits(text, needles)
        if not hits:
            continue
        if category in {'release', 'release_date'} and patch_hits:
            continue
        return {
            'category': category,
            'is_novelty': int(category in NOVELTY_CATEGORIES),
            'match_reason': ', '.join(hits[:5]),
        }
    return {'category': 'other', 'is_novelty': 0, 'match_reason': ''}


def category_label(category: str) -> str:
    return CATEGORY_LABELS.get(category, 'прочее')


def mode_matches(category: str, is_novelty: int, mode: str) -> bool:
    if mode == 'all':
        return True
    if mode == 'novelties':
        return bool(is_novelty)
    if mode == 'releases':
        return category in RELEASE_CATEGORIES
    return False
