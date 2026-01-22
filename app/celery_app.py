from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "crypto_prices",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks.prices"],
)

celery_app.conf.update(
    timezone="UTC",
    enable_utc=True,
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
)

celery_app.conf.beat_schedule = {
    "fetch-deribit-prices-every-minute": {
        "task": "app.tasks.prices.fetch_deribit_prices",
        "schedule": 60.0,
    }
}
