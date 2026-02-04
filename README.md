# crypto-prices

Сервис собирает **index price** (BTC/USD и ETH/USD) с биржи Deribit раз в минуту и сохраняет в PostgreSQL.
Предоставляет REST API (FastAPI) для получения истории цен, последней цены и фильтрации по диапазону дат (Unix timestamp).

## Tech stack

- Python 3.12
- FastAPI
- SQLAlchemy + Alembic
- PostgreSQL
- Celery + Redis
- Docker Compose

## Project structure

- `app/main.py` - FastAPI app (роутеры, /check)
- `app/api/` - REST API роутеры и схемы
- `app/db/` - модели, сессия, миграции, storage слой
- `app/deribit/` - клиент Deribit (aiohttp)
- `app/tasks/` - Celery задачи
- `app/celery_app.py` - Celery app + schedule (каждую минуту)
- `tests/` - unit-тесты

## Run with Docker (recommended)

### 1) Environment

Docker Compose использует `.env.docker`.

Создайте `.env.docker` (или скопируйте из `.env.example`, если он есть) и убедитесь, что в нём задано:

```env
DATABASE_URL=postgresql+psycopg://crypto_prices:crypto_prices@db:5432/crypto_prices
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/1
```

### 2) Start services

```bash
docker compose up -d --build
```

Поднимутся сервисы:
- PostgreSQL (`db`)
- Redis (`redis`)
- FastAPI (`api`)
- Celery worker (`celery_worker`)
- Celery beat (`celery_beat`)

### 3) Apply migrations

Первый запуск базы требует миграций:

```bash
docker compose run --rm api python -m alembic upgrade head
```

### 4) Check API

Swagger:
- http://localhost:8000/docs

Сheck:
- http://localhost:8000/check

Проверка данных:
- `GET /prices/latest?ticker=btc_usd`
- `GET /prices/latest?ticker=eth_usd`

## Run tests (locally)

Тесты используют SQLite in-memory.

```bash
pytest
```

## Useful Docker commands

Посмотреть статус:
```bash
docker compose ps
```

Логи (все сервисы):
```bash
docker compose logs -f
```

Логи Celery worker:
```bash
docker compose logs -f celery_worker
```

Остановить:
```bash
docker compose down
```

Остановить и удалить volume с данными БД:
```bash
docker compose down -v
```