from decimal import Decimal

from pydantic import BaseModel


class PriceRecordOut(BaseModel):
    id: int
    ticker: str
    price: Decimal
    unix_ts: int

    model_config = {"from_attributes": True}
