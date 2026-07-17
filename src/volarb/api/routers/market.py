from __future__ import annotations

from fastapi import APIRouter, HTTPException

from ...pricing.black_scholes import OptionParams, price, greeks
from ...pricing.implied_vol import implied_vol
from ..schemas import (
    OptionPriceRequest, OptionPriceResponse,
    ImpliedVolRequest, ImpliedVolResponse,
)

router = APIRouter(prefix="/market", tags=["market"])


@router.post("/price", response_model=OptionPriceResponse)
def price_option(req: OptionPriceRequest) -> OptionPriceResponse:
    params = OptionParams(**req.model_dump())
    try:
        p = price(params)
        g = greeks(params)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return OptionPriceResponse(price=p, delta=g.delta, gamma=g.gamma, vega=g.vega, theta=g.theta, rho=g.rho)


@router.post("/implied-vol", response_model=ImpliedVolResponse)
def solve_implied_vol(req: ImpliedVolRequest) -> ImpliedVolResponse:
    params = OptionParams(
        spot=req.spot, strike=req.strike, time_to_expiry=req.time_to_expiry,
        rate=req.rate, vol=0.3, dividend_yield=req.dividend_yield, is_call=req.is_call,
    )
    try:
        iv = implied_vol(req.market_price, params)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))
    return ImpliedVolResponse(implied_vol=iv)
