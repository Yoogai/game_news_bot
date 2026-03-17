FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1     PYTHONUNBUFFERED=1

WORKDIR /app

RUN useradd --create-home --shell /usr/sbin/nologin appuser

COPY pyproject.toml README.md ./
COPY src ./src
COPY tests ./tests

RUN pip install --no-cache-dir --upgrade pip     && pip install --no-cache-dir .     && mkdir -p /app/data     && chown -R appuser:appuser /app

USER appuser

ENTRYPOINT ["python", "-m", "game_news_bot.main"]
