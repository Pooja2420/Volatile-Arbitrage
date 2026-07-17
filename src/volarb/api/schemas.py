from __future__ import annotations

from pydantic import BaseModel, Field


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class OptionPriceRequest(BaseModel):
    spot: float = Field(gt=0)
    strike: float = Field(gt=0)
    time_to_expiry: float = Field(gt=0, description="Years to expiry")
    rate: float = 0.04
    vol: float = Field(gt=0)
    dividend_yield: float = 0.0
    is_call: bool = True


class OptionPriceResponse(BaseModel):
    price: float
    delta: float
    gamma: float
    vega: float
    theta: float
    rho: float


class ImpliedVolRequest(BaseModel):
    market_price: float = Field(gt=0)
    spot: float = Field(gt=0)
    strike: float = Field(gt=0)
    time_to_expiry: float = Field(gt=0)
    rate: float = 0.04
    dividend_yield: float = 0.0
    is_call: bool = True


class ImpliedVolResponse(BaseModel):
    implied_vol: float


class BacktestRequest(BaseModel):
    ticker: str = Field(min_length=1, max_length=10)
    start: str
    end: str
    lookback: int = Field(default=60, ge=5, le=252)
    entry_z: float = Field(default=1.0, gt=0)
    exit_z: float = Field(default=0.25, ge=0)
    holding_days: int = Field(default=21, ge=1, le=126)
    rv_window: int = Field(default=20, ge=5, le=90)
    capital_base: float = Field(default=100_000.0, gt=0)


class BacktestSummary(BaseModel):
    total_pnl: float
    sharpe: float
    sortino: float
    max_drawdown: float
    cagr: float
    n_days: int


class EquityPoint(BaseModel):
    date: str
    equity: float
    direction: str


class BacktestResponse(BaseModel):
    summary: BacktestSummary
    equity_curve: list[EquityPoint]
