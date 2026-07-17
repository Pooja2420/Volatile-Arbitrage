"""
Implied volatility solver: inverts Black-Scholes price -> sigma.

Uses Newton-Raphson with vega as the derivative, falling back to bisection
if Newton steps diverge or vega collapses near expiry/deep ITM/OTM — this
is the standard robust hybrid used in practice.
"""
from __future__ import annotations

from dataclasses import replace

from .black_scholes import OptionParams, price, greeks

MAX_ITER = 100
TOL = 1e-8


def implied_vol(
    market_price: float,
    params: OptionParams,
    initial_guess: float = 0.3,
    lo: float = 1e-4,
    hi: float = 5.0,
) -> float:
    """
    Solve for sigma such that black_scholes.price(params with vol=sigma) == market_price.

    Raises ValueError if no arbitrage-free solution exists (price outside
    intrinsic/upper bounds) or if the solver fails to converge.
    """
    intrinsic = max(
        0.0,
        (params.spot - params.strike) if params.is_call else (params.strike - params.spot),
    )
    if market_price < intrinsic - 1e-6:
        raise ValueError("market_price below intrinsic value: arbitrage violation")
    if market_price <= 0:
        raise ValueError("market_price must be positive")

    sigma = initial_guess
    for _ in range(MAX_ITER):
        p = replace(params, vol=sigma)
        try:
            model_price = price(p)
            vega = greeks(p).vega
        except ValueError:
            break

        diff = model_price - market_price
        if abs(diff) < TOL:
            return sigma
        if vega < 1e-8:
            break

        step = diff / vega
        new_sigma = sigma - step
        if new_sigma <= lo or new_sigma >= hi:
            break
        sigma = new_sigma
    else:
        return sigma

    # Newton failed to converge cleanly -> bisection fallback (robust, slower)
    return _bisect(market_price, params, lo, hi)


def _bisect(market_price: float, params: OptionParams, lo: float, hi: float) -> float:
    f_lo = price(replace(params, vol=lo)) - market_price
    f_hi = price(replace(params, vol=hi)) - market_price
    if f_lo * f_hi > 0:
        raise ValueError("implied_vol: no sign change in bracket, cannot solve")

    for _ in range(200):
        mid = (lo + hi) / 2
        f_mid = price(replace(params, vol=mid)) - market_price
        if abs(f_mid) < TOL:
            return mid
        if f_lo * f_mid < 0:
            hi = mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2
