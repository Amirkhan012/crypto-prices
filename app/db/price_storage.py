from typing import Sequence

from sqlalchemy import Select, desc, select
from sqlalchemy.orm import Session

from app.db.models import PriceRecord


class PriceStorage:
    """
    Мини-слой доступа к данным для таблицы price_records.
    Здесь только операции с БД — без FastAPI и без Celery логики.
    """

    def __init__(self, db: Session) -> None:
        self._db = db

    def add_price(
        self,
        *,
        ticker: str,
        price: float,
        unix_ts: int
    ) -> PriceRecord:
        """
        Сохраняет одну цену в БД и возвращает сохранённую запись.
        """
        record = PriceRecord(ticker=ticker, price=price, unix_ts=unix_ts)
        self._db.add(record)
        self._db.commit()
        self._db.refresh(record)

        return record

    def get_all_by_ticker(
        self,
        *,
        ticker: str,
        limit: int = 1000,
        offset: int = 0
    ) -> list[PriceRecord]:
        """
        Возвращает все записи по тикеру (с limit/offset).
        Сортируем по времени по возрастанию, чтобы график/история
        шли по порядку.
        """
        stmt = (
            select(PriceRecord)
            .where(PriceRecord.ticker == ticker)
            .order_by(PriceRecord.unix_ts.asc())
            .limit(limit)
            .offset(offset)
        )

        return self._db.execute(stmt).scalars().all()

    def get_latest_by_ticker(self, *, ticker: str) -> PriceRecord | None:
        """
        Возвращает самую свежую запись по тикеру (или None, если записей нет).
        """
        stmt: Select[tuple[PriceRecord]] = (
            select(PriceRecord)
            .where(PriceRecord.ticker == ticker)
            .order_by(desc(PriceRecord.unix_ts))
            .limit(1)
        )
        return self._db.execute(stmt).scalars().first()

    def get_by_ticker_and_range(
        self,
        *,
        ticker: str,
        from_unix_ts: int,
        to_unix_ts: int,
        limit: int = 1000,
        offset: int = 0,
    ) -> Sequence[PriceRecord]:
        """
        Возвращает записи по тикеру за диапазон времени
        (from_unix_ts..to_unix_ts).
        """
        stmt: Select[tuple[PriceRecord]] = (
            select(PriceRecord)
            .where(
                PriceRecord.ticker == ticker,
                PriceRecord.unix_ts >= from_unix_ts,
                PriceRecord.unix_ts <= to_unix_ts,
            )
            .order_by(PriceRecord.unix_ts.asc())
            .limit(limit)
            .offset(offset)
        )
        return self._db.execute(stmt).scalars().all()
