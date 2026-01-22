import aiohttp


class DeribitClient:
    """
    Клиент Deribit для получения index price по
    index_name (btc_usd, eth_usd).
    """

    def __init__(self, base_url: str = "https://www.deribit.com") -> None:
        self._base_url = base_url

    async def get_index_price(
        self,
        session: aiohttp.ClientSession,
        *,
        index_name: str
    ) -> float:
        """
        Делает GET запрос к Deribit и возвращает текущий index price.

        index_name: "btc_usd" или "eth_usd"
        """
        url = f"{self._base_url}/api/v2/public/get_index_price"
        params = {"index_name": index_name}

        async with session.get(
            url,
            params=params,
        ) as resp:
            resp.raise_for_status()
            payload = await resp.json()

        result = payload.get("result") or {}
        price = result.get("index_price")
        if price is None:
            raise ValueError(f"Unexpected Deribit response: {payload}")

        return float(price)
