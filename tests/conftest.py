from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.models import Base
from app.db.session import db_session
from app.main import create_app


@pytest.fixture()
def db() -> Iterator[Session]:
    """Создает тестовую базу данных SQLite в оперативной памяти."""
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,)
    TestingSessionLocal = sessionmaker(
        bind=engine, autoflush=False, autocommit=False)

    Base.metadata.create_all(bind=engine)

    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture()
def client(db: Session) -> Iterator[TestClient]:
    """Создает тестового клиента FastAPI с подменой БД на тестовую."""
    app = create_app()

    def override_db_session() -> Iterator[Session]:
        """Подменяет продакшн БД на тестовую сессию."""
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[db_session] = override_db_session

    with TestClient(app) as c:
        yield c
