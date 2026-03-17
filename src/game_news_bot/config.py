from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    bot_token: str
    bot_name: str
    check_interval_seconds: int
    latest_fetch_limit: int
    database_path: Path
    log_level: str


def load_settings() -> Settings:
    load_dotenv()
    bot_token = os.getenv("BOT_TOKEN", "").strip()
    if not bot_token:
        raise RuntimeError("BOT_TOKEN is not configured")

    database_path = Path(os.getenv("DATABASE_PATH", "/app/data/bot_v2.db"))
    return Settings(
        bot_token=bot_token,
        bot_name=os.getenv("BOT_NAME", "Игровой вестник"),
        check_interval_seconds=int(os.getenv("CHECK_INTERVAL_SECONDS", "300")),
        latest_fetch_limit=int(os.getenv("LATEST_FETCH_LIMIT", "8")),
        database_path=database_path,
        log_level=os.getenv("LOG_LEVEL", "INFO").upper(),
    )
