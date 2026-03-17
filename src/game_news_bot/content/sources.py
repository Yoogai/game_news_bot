from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class SourceConfig:
    code: str
    title: str
    base_url: str
    kind: str
    endpoint: str
    article_url_re: re.Pattern[str] | None = None
    enabled: bool = True


SOURCES: dict[str, SourceConfig] = {
    "ixbt": SourceConfig(
        code="ixbt",
        title="iXBT.games",
        base_url="https://ixbt.games",
        kind="html",
        endpoint="https://ixbt.games/news/",
        article_url_re=re.compile(r"^https://ixbt\.games/news/\d{4}/\d{2}/\d{2}/.+\.html$"),
    ),
    "stopgame": SourceConfig(
        code="stopgame",
        title="StopGame",
        base_url="https://stopgame.ru",
        kind="rss",
        endpoint="https://rss.stopgame.ru/rss_news.xml",
    ),
    "igromania": SourceConfig(
        code="igromania",
        title="Игромания",
        base_url="https://www.igromania.ru",
        kind="html",
        endpoint="https://www.igromania.ru/igrovyie-novosti/",
        article_url_re=re.compile(r"^https://www\.igromania\.ru/(?:news|article)/\d+/[^?#]+/?$"),
    ),
    "goha": SourceConfig(
        code="goha",
        title="GoHa.Ru",
        base_url="https://www.goha.ru",
        kind="rss",
        endpoint="https://www.goha.ru/rss/videogames",
    ),
}

DEFAULT_SOURCE_CODE = "ixbt"
MODE_LABELS = {
    "all": "всё",
    "novelties": "только новинки",
    "releases": "релизы и даты",
}
