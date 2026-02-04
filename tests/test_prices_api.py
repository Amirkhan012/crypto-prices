from decimal import Decimal

from sqlalchemy.orm import Session

from app.db.models import PriceRecord


def _seed_btc(db: Session) -> None:
    """Добавляет тестовые записи цен BTC в БД."""
    db.add_all(
        [
            PriceRecord(
                ticker="btc_usd", price=Decimal("100.0"), unix_ts=1000),
            PriceRecord(
                ticker="btc_usd", price=Decimal("200.0"), unix_ts=2000),
            PriceRecord(
                ticker="btc_usd", price=Decimal("300.0"), unix_ts=3000),
        ]
    )
    db.commit()


def _seed_eth(db: Session) -> None:
    """Добавляет тестовые записи цен ETH в БД."""
    db.add_all(
        [
            PriceRecord(ticker="eth_usd", price=Decimal("10.0"), unix_ts=1500),
            PriceRecord(ticker="eth_usd", price=Decimal("20.0"), unix_ts=2500),
            PriceRecord(ticker="eth_usd", price=Decimal("30.0"), unix_ts=3500),
        ]
    )
    db.commit()


def test_latest_price_returns_latest_record(client, db: Session) -> None:
    """Проверяет получение последней цены по тикеру у BTC."""
    _seed_btc(db)

    resp = client.get("/prices/latest", params={"ticker": "btc_usd"})
    assert resp.status_code == 200

    data = resp.json()
    assert data["ticker"] == "btc_usd"
    assert data["unix_ts"] == 3000


def test_get_all_prices_returns_list(client, db: Session) -> None:
    """Проверяет получение всех цен по тикеру."""
    _seed_btc(db)

    resp = client.get("/prices", params={"ticker": "btc_usd"})
    assert resp.status_code == 200

    data = resp.json()
    assert isinstance(data, list)
    assert len(data) == 3
    assert data[0]["unix_ts"] == 1000
    assert data[-1]["unix_ts"] == 3000


def test_get_prices_by_date_filters_range(client, db: Session) -> None:
    """Проверяет фильтрацию цен по временному диапазону для BTC."""
    _seed_btc(db)

    resp = client.get(
        "/prices/by-date",
        params={"ticker": "btc_usd", "from_ts": 1500, "to_ts": 2500},
    )
    assert resp.status_code == 200

    data = resp.json()
    assert len(data) == 1
    assert data[0]["unix_ts"] == 2000


def test_by_date_invalid_range_returns_422(client, db: Session) -> None:
    """Проверяет ошибку при некорректном временном диапазоне."""
    _seed_btc(db)

    resp = client.get(
        "/prices/by-date",
        params={"ticker": "btc_usd", "from_ts": 3000, "to_ts": 1000},
    )
    assert resp.status_code == 422


def test_invalid_ticker_returns_400(client, db: Session) -> None:
    """Проверяет ошибку при запросе несуществующего тикера."""
    resp = client.get("/prices/latest", params={"ticker": "doge_usd"})
    assert resp.status_code == 400


def test_latest_price_no_data_returns_404(client, db: Session) -> None:
    """Проверяет ошибку при отсутствии данных по тикеру."""
    resp = client.get("/prices/latest", params={"ticker": "btc_usd"})
    assert resp.status_code == 404


def test_two_tickers_are_independent(client, db: Session) -> None:
    """Проверяет независимость данных разных тикеров."""
    _seed_btc(db)
    _seed_eth(db)

    resp_btc = client.get("/prices/latest", params={"ticker": "btc_usd"})
    resp_eth = client.get("/prices/latest", params={"ticker": "eth_usd"})

    assert resp_btc.status_code == 200
    assert resp_eth.status_code == 200

    assert resp_btc.json()["unix_ts"] == 3000
    assert resp_eth.json()["unix_ts"] == 3500
