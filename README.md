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

## Design decisions

### 1) Разделение на слои
В роутерах FastAPI оставлена только HTTP-логика.
SQL-запросы вынесены в `PriceStorage`(app.db.price_storage.py). Так код проще читать и тестировать, так как API не смешивается с запросами к БД.

### 2) Одна DB Session на один запрос.
Мы создаём новую сессию для каждого запроса к API и каждой фоновой задачи, а после работы её закрываем. Так не накапливаются старые подключения, и база не перегружается.

### 3) Храним время как Unix timestamp
По заданию нужно сохранять время в Unix timestamp, поэтому мы сохраняем `unix_ts` как целое число. Так проще делать фильтр сравнения по времени.

### 4) Индекс по (ticker, unix_ts) для быстрых запросов
Основные запросы приложения:
- получить последнюю цену по тикеру
- получить цены по тикеру за диапазон времени  
Поэтому добавлен индекс на `(ticker, unix_ts)`, чтобы эти запросы выполнялись быстрее при росте данных.

### 5) Async используется только для HTTP к Deribit
Deribit клиент написан на `aiohttp`. Работа с БД и Celery-задачи оставлены синхронными, это проще в реализации и достаточно для данного объема операций.

### 6) Docker Compose как основной способ запуска
Проект можно поднять одной командой через Docker Compose: приложение, PostgreSQL, Redis, Celery worker и Celery beat. Хотя в ТЗ было сказано "Развернуть приложение в двух контейнерах для приложения и базы данных", я посчитал, что будет лучше и намного удобнее поднять и другие контейнеры.
