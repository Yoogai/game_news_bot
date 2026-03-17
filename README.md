# Game News Bot

Production-ready основа для Telegram-бота игровых новостей на `aiogram 3.26.0`.

Бот собирает новости из нескольких источников, сохраняет их в SQLite, показывает свежую ленту, поддерживает подписки и рассылает новые записи в фоне. Проект подготовлен под публикацию в GitHub и деплой на VPS в отдельном Docker-контейнере.

## Features

- несколько игровых источников;
- режимы подписки `all`, `novelties`, `releases`;
- фоновый polling и авторассылка;
- SQLite как простое и удобное persistent-хранилище;
- кнопочный UX для массового пользователя;
- модульная структура проекта;
- Docker + Docker Compose для локального и production-запуска;
- GitHub Actions для базового CI.

## Tech Stack

- Python 3.11
- aiogram 3.26.0
- requests
- BeautifulSoup4
- SQLite
- Docker / Docker Compose

## Project Structure

```text
.
├── .github/workflows/ci.yml
├── compose.yml
├── compose.prod.yml
├── Dockerfile
├── pyproject.toml
├── README.md
├── src/game_news_bot/
│   ├── config.py
│   ├── logging_setup.py
│   ├── main.py
│   ├── content/
│   ├── domain/
│   ├── services/
│   ├── storage/
│   └── telegram/
└── tests/
```

## Supported Sources

- `iXBT.games` (`ixbt`)
- `StopGame` (`stopgame`)
- `Игромания` (`igromania`)
- `GoHa.Ru` (`goha`)

## Subscription Modes

- `all` — всё
- `novelties` — только новинки
- `releases` — релизы и даты

## Bot Commands

- `/start`
- `/help`
- `/sources`
- `/latest [source] [mode]`
- `/subscribe <source> [mode]`
- `/unsubscribe <source>`
- `/my`

## Main UI Buttons

- `📰 Лента`
- `🔥 Релизы`
- `🎮 Источники`
- `⭐ Мои подписки`
- `🔔 Подписаться`
- `🔕 Отписаться`
- `❓ Помощь`

## Environment Variables

| Variable | Required | Default | Description |
|---|---:|---|---|
| `BOT_TOKEN` | yes | — | Telegram bot token |
| `BOT_NAME` | no | `Игровой вестник` | display name |
| `CHECK_INTERVAL_SECONDS` | no | `300` | background polling interval |
| `LATEST_FETCH_LIMIT` | no | `8` | fetch limit per source check |
| `DATABASE_PATH` | no | `/app/data/bot_v2.db` | SQLite file path |
| `LOG_LEVEL` | no | `INFO` | logging level |

Create local env file:

```bash
cp .env.example .env
```

## Local Development

### Run without Docker

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
python -m game_news_bot.main
```

### Run with Docker Compose

```bash
cp .env.example .env
mkdir -p data
docker compose up --build -d
```

Useful commands:

```bash
docker compose logs -f bot
docker compose ps
docker compose down
```

## Production Deployment on VPS

### Recommended Layout

This repository assumes that the bot lives in its own directory and has its own compose stack on the server.

Example:

```text
/opt/bots/game-news-bot/
  ├── .env
  ├── compose.yml
  ├── compose.prod.yml
  ├── data/
  └── repo files...
```

### First Deploy

```bash
git clone <your-repository-url> game-news-bot
cd game-news-bot
cp .env.example .env
mkdir -p data
docker compose -f compose.yml -f compose.prod.yml up -d --build
```

### Update After New Push

```bash
git pull
docker compose -f compose.yml -f compose.prod.yml up -d --build
```

### Check Runtime Status

```bash
docker compose ps
docker compose logs -f bot
```

## CI

GitHub Actions workflow does two things:

1. installs the package and runs `pytest`;
2. checks that the Docker image builds successfully.

Workflow file:

```text
.github/workflows/ci.yml
```

## Testing

```bash
pip install -e .
pip install pytest
pytest -q
```

## Notes for Production

- current deployment model uses long polling;
- run only one polling process per bot token;
- for a single small bot on VPS this is fine;
- if you later need horizontal scaling, move to webhook mode.

## Release Checklist

- [ ] fill `.env` with real token;
- [ ] verify bot commands on a live token;
- [ ] test subscriptions and unsubscriptions;
- [ ] verify background delivery from all sources;
- [ ] inspect logs for at least one full polling cycle;
- [ ] push repository to GitHub;
- [ ] deploy on VPS;
- [ ] keep `data/` on a persistent volume.

## License

Add a license before publishing the repository publicly.
