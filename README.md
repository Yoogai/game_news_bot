# Game News Bot

Telegram-бот игровых новостей на `aiogram 3`, рассчитанный на запуск в отдельном Docker-стеке и деплой на VPS через GitHub Actions.

## Что делает бот

- собирает игровые новости из нескольких источников;
- сохраняет их в SQLite;
- показывает свежую ленту по кнопкам и командам;
- поддерживает подписки по источникам и режимам;
- рассылает новые материалы в фоне.

## Стек

- Python 3.11
- aiogram 3
- BeautifulSoup4 / requests
- SQLite
- Docker / Docker Compose
- GitHub Actions

## Поддерживаемые источники

- `iXBT.games` (`ixbt`)
- `StopGame` (`stopgame`)
- `Игромания` (`igromania`)
- `GoHa.Ru` (`goha`)

## Режимы подписки

- `all` — всё
- `novelties` — только новинки
- `releases` — релизы и даты

## Основные команды

- `/start`
- `/help`
- `/sources`
- `/latest [source] [mode]`
- `/subscribe <source> [mode]`
- `/unsubscribe <source>`
- `/my`

## Переменные окружения

| Variable | Required | Default | Description |
|---|---:|---|---|
| `BOT_TOKEN` | yes | — | Telegram bot token |
| `BOT_NAME` | no | `Игровой вестник` | отображаемое имя |
| `CHECK_INTERVAL_SECONDS` | no | `300` | интервал фонового опроса |
| `LATEST_FETCH_LIMIT` | no | `8` | лимит новостей за один проход |
| `DATABASE_PATH` | no | `/app/data/bot_v2.db` | путь к SQLite |
| `LOG_LEVEL` | no | `INFO` | уровень логирования |

Создай локальный env-файл:

```bash
cp .env.example .env
```

## Локальный запуск через Docker

```bash
cp .env.example .env
mkdir -p data
docker compose up -d --build
```

Полезные команды:

```bash
docker compose ps
docker compose logs -f bot
docker compose down
```

## Продовый запуск на VPS

Рекомендуемая схема — отдельная папка и отдельный compose-стек, например:

```text
/opt/game_news_bot/
  ├── .env
  ├── compose.yml
  ├── compose.prod.yml
  ├── data/
  └── repo files...
```

Первое развертывание:

```bash
sudo mkdir -p /opt/game_news_bot
sudo chown -R "$USER":"$USER" /opt/game_news_bot
cd /opt/game_news_bot
git clone https://github.com/Yoogai/game_news_bot.git .
cp .env.example .env
mkdir -p data
sudo chown -R 1000:1000 data
docker compose -f compose.yml -f compose.prod.yml up -d --build
```

Проверка:

```bash
docker compose -f compose.yml -f compose.prod.yml ps
docker compose -f compose.yml -f compose.prod.yml logs -f
```

## Автодеплой через GitHub Actions

### Что делает workflow

Файл `.github/workflows/ci.yml`:

1. запускает тесты;
2. проверяет сборку Docker-образа;
3. после push в `main` подключается к VPS по SSH;
4. выполняет `git fetch`, `git reset --hard origin/main` и `docker compose ... up -d --build`.

### Что нужно подготовить на сервере один раз

1. Репозиторий уже должен быть клонирован в папку деплоя, например `/opt/game_news_bot`.
2. В этой папке должен лежать рабочий `.env`.
3. Папка `data/` должна существовать и быть доступна пользователю контейнера.
4. Пользователь деплоя должен уметь запускать `docker compose` **без интерактивного sudo-пароля**.

### Какие secrets создать в GitHub

Создай environment `production` и добавь туда secrets:

- `DEPLOY_HOST` — IP или домен VPS
- `DEPLOY_PORT` — SSH-порт, обычно `22`
- `DEPLOY_USER` — пользователь на VPS, например `nobu`
- `DEPLOY_PATH` — путь к проекту на сервере, например `/opt/game_news_bot`
- `DEPLOY_SSH_KEY` — приватный SSH-ключ, которым GitHub Actions будет входить на сервер
- `DEPLOY_KNOWN_HOSTS` — содержимое `known_hosts` для VPS

### Как подготовить SSH-ключ для деплоя

Локально создай отдельную пару ключей:

```bash
ssh-keygen -t ed25519 -C "game-news-bot-deploy" -f ~/.ssh/game_news_bot_actions
```

Дальше:

- содержимое `~/.ssh/game_news_bot_actions.pub` добавь на VPS в `~/.ssh/authorized_keys` пользователя деплоя;
- содержимое приватного ключа `~/.ssh/game_news_bot_actions` сохрани в GitHub secret `DEPLOY_SSH_KEY`;
- `known_hosts` для сервера можно получить через:

```bash
ssh-keyscan -H <your-server-host>
```

и сохранить результат в secret `DEPLOY_KNOWN_HOSTS`.

### Как работает обновление

После push в `main` workflow сам выполнит на сервере:

```bash
git fetch --all --prune
git reset --hard origin/main
mkdir -p data
docker compose -f compose.yml -f compose.prod.yml up -d --build
```

## Проверка после деплоя

- бот отвечает на `/start`;
- открываются `Источники`, `Мои подписки`, `Лента`;
- создаётся `data/bot_v2.db`;
- в логах нет traceback;
- `docker compose ps` показывает контейнер в статусе `Up`.

## Тесты

```bash
pip install -e .
pip install pytest
pytest -q
```

## Продовые замечания

- текущая модель использует long polling;
- для одного бота в отдельном контейнере это нормально;
- для горизонтального масштабирования позже лучше перейти на webhook.
