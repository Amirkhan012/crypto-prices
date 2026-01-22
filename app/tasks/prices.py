import asyncio
import time

import aiohttp

from app.celery_app import celery_app
from app.db.price_storage import PriceStorage
from app.db.session import get_db
from app.deribit.client import DeribitClient


async def _fetch_two_prices() -> dict[str, float]:
    """Асинхронно получает цены BTC и ETH с биржи Deribit."""
    client = DeribitClient()
    timeout = aiohttp.ClientTimeout(total=10)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        btc_coro = client.get_index_price(session, index_name="btc_usd")
        eth_coro = client.get_index_price(session, index_name="eth_usd")
        btc_price, eth_price = await asyncio.gather(btc_coro, eth_coro)

    return {"btc_usd": btc_price, "eth_usd": eth_price}


@celery_app.task(name="app.tasks.prices.fetch_deribit_prices")
def fetch_deribit_prices() -> None:
    """
    Celery task: раз в минуту берёт index price для
    btc_usd и eth_usd и сохраняет в Postgres.
    """
    prices = asyncio.run(_fetch_two_prices())
    unix_ts = int(time.time())

    db = get_db()
    try:
        storage = PriceStorage(db)
        storage.add_price(
            ticker="btc_usd",
            price=prices["btc_usd"],
            unix_ts=unix_ts)
        storage.add_price(
            ticker="eth_usd",
            price=prices["eth_usd"],
            unix_ts=unix_ts)
    finally:
        db.close()
