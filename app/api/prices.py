from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.schemas import PriceRecordOut
from app.db.price_storage import PriceStorage
from app.db.session import db_session

router = APIRouter(prefix="/prices", tags=["prices"])

ALLOWED_TICKERS = {"btc_usd", "eth_usd"}


def normalize_ticker(ticker: str) -> str:
    """
    Нормализует тикер (strip + lower) и проверяет,
    что он btc_usd или eth_usd.
    """
    t = ticker.strip().lower()
    if t not in ALLOWED_TICKERS:
        raise HTTPException(
            status_code=400, detail="ticker must be btc_usd or eth_usd")
    return t


@router.get("", response_model=list[PriceRecordOut])
def get_all_prices(
    ticker: str,
    limit: int = 1000,
    offset: int = 0,
    db: Session = Depends(db_session),
) -> list[PriceRecordOut]:
    """
    GET /prices: вернуть записи по тикеру (ticker обязателен).
    Поддерживает limit/offset.
    """
    ticker = normalize_ticker(ticker)
    storage = PriceStorage(db)
    return storage.get_all_by_ticker(ticker=ticker, limit=limit, offset=offset)


@router.get("/latest", response_model=PriceRecordOut)
def get_latest_price(
    ticker: str,
    db: Session = Depends(db_session),
) -> PriceRecordOut:
    """
    GET /prices/latest: вернуть самую свежую запись по тикеру или 404,
    если данных нет.
    """
    ticker = normalize_ticker(ticker)
    storage = PriceStorage(db)
    record = storage.get_latest_by_ticker(ticker=ticker)
    if record is None:
        raise HTTPException(status_code=404, detail="no data yet")
    return record


@router.get("/by-date", response_model=list[PriceRecordOut])
def get_prices_by_date(
    ticker: str,
    from_ts: int,
    to_ts: int,
    limit: int = 1000,
    offset: int = 0,
    db: Session = Depends(db_session),
) -> list[PriceRecordOut]:
    """
    GET /prices/by-date: вернуть записи по тикеру за диапазон
    from_ts..to_ts (from_ts <= to_ts).
    """
    ticker = normalize_ticker(ticker)

    if from_ts > to_ts:
        raise HTTPException(status_code=422, detail="from_ts must be <= to_ts")

    storage = PriceStorage(db)
    return list(
        storage.get_by_ticker_and_range(
            ticker=ticker,
            from_unix_ts=from_ts,
            to_unix_ts=to_ts,
            limit=limit,
            offset=offset,
        )
    )
