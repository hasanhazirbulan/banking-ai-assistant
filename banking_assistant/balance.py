from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Balance(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    account_id: str = Field(pattern=r"^DEMO-[0-9]{3}$")
    amount: Decimal = Field(decimal_places=2, allow_inf_nan=False)
    currency: Literal["TRY"] = "TRY"


class BalanceFound(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["ok"] = "ok"
    answer: str
    sources: list[str] = Field(min_length=1)
    data: Balance


class BalanceNotFound(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["not_found"] = "not_found"
    answer: str
    sources: list[str] = Field(min_length=1)
    data: None = None


DEMO_BALANCES = {"DEMO-001": Balance(account_id="DEMO-001", amount=Decimal("1250.50"))}


def lookup_balance(account_id: str) -> BalanceFound | BalanceNotFound:
    balance = DEMO_BALANCES.get(account_id.strip().upper())
    sources = ["synthetic:demo-balances"]
    if balance is None:
        return BalanceNotFound(answer="Demo hesabı bulunamadı.", sources=sources)

    return BalanceFound(
        answer=f"{balance.account_id} bakiyesi {balance.amount:.2f} {balance.currency}.",
        sources=sources,
        data=balance,
    )
