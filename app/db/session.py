from functools import lru_cache
from typing import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings


@lru_cache
def get_engine():
    """Создает и кэширует движок подключения к БД."""
    return create_engine(
        settings.database_url,
        pool_pre_ping=True,
    )


@lru_cache
def get_sessionmaker():
    """Создает и кэширует фабрику сессий БД."""
    return sessionmaker(
        bind=get_engine(),
        autoflush=False,
        autocommit=False,
        class_=Session,
    )


def get_db() -> Session:
    """Создает новую сессию БД из фабрики."""
    return get_sessionmaker()()


def db_session() -> Iterator[Session]:
    """Генератор сессий БД для использования в FastAPI."""
    db = get_db()
    try:
        yield db
    finally:
        db.close()
