from pydantic import BaseModel, Field, PositiveInt


class SubscribeIn(BaseModel):
    amount: PositiveInt = Field(..., description="Monto de vinculación en COP")


class TxOut(BaseModel):
    txId: str
    type: str
    fundId: str
    amount: int
    ts: str


class FundOut(BaseModel):
    fundId: str
    name: str
    category: str
    minAmount: int
