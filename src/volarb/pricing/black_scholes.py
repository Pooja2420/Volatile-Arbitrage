"""
Black-Scholes-Merton pricing and Greeks for European options.

All rates/vols are annualized, continuous compounding. Dividend yield `q`
supported so the module works for equities, indices, and FX (q = foreign rate).
"""
from __future__ import annotations

from dataclasses import dataclass
from math import log, sqrt, exp
from scipy.stats import norm


@dataclass(frozen=True)
class OptionParams:
    spot: float          # S
    strike: float        # K
    time_to_expiry: float  # T, in years
    rate: float           # r, risk-free rate
    vol: float            # sigma, annualized
    dividend_yield: float = 0.0  # q
    is_call: bool = True


def _d1_d2(p: OptionParams) -> tuple[float, float]:
    if p.time_to_expiry <= 0 or p.vol <= 0:
        raise ValueError("time_to_expiry and vol must be > 0")
    d1 = (
        log(p.spot / p.strike)
        + (p.rate - p.dividend_yield + 0.5 * p.vol ** 2) * p.time_to_expiry
    ) / (p.vol * sqrt(p.time_to_expiry))
    d2 = d1 - p.vol * sqrt(p.time_to_expiry)
    return d1, d2


def price(p: OptionParams) -> float:
    """European option price under Black-Scholes-Merton."""
    d1, d2 = _d1_d2(p)
    disc_q = exp(-p.dividend_yield * p.time_to_expiry)
    disc_r = exp(-p.rate * p.time_to_expiry)
    if p.is_call:
        return p.spot * disc_q * norm.cdf(d1) - p.strike * disc_r * norm.cdf(d2)
    return p.strike * disc_r * norm.cdf(-d2) - p.spot * disc_q * norm.cdf(-d1)


@dataclass(frozen=True)
class Greeks:
    delta: float
    gamma: float
    vega: float   # per 1.00 (100%) change in vol; divide by 100 for per-vol-point
    theta: float  # per year; divide by 365 for per-day
    rho: float


def greeks(p: OptionParams) -> Greeks:
    d1, d2 = _d1_d2(p)
    disc_q = exp(-p.dividend_yield * p.time_to_expiry)
    disc_r = exp(-p.rate * p.time_to_expiry)
    pdf_d1 = norm.pdf(d1)
    sqrt_t = sqrt(p.time_to_expiry)

    gamma = disc_q * pdf_d1 / (p.spot * p.vol * sqrt_t)
    vega = p.spot * disc_q * pdf_d1 * sqrt_t

    if p.is_call:
        delta = disc_q * norm.cdf(d1)
        theta = (
            -disc_q * p.spot * pdf_d1 * p.vol / (2 * sqrt_t)
            - p.rate * p.strike * disc_r * norm.cdf(d2)
            + p.dividend_yield * p.spot * disc_q * norm.cdf(d1)
        )
        rho = p.strike * p.time_to_expiry * disc_r * norm.cdf(d2)
    else:
        delta = disc_q * (norm.cdf(d1) - 1)
        theta = (
            -disc_q * p.spot * pdf_d1 * p.vol / (2 * sqrt_t)
            + p.rate * p.strike * disc_r * norm.cdf(-d2)
            - p.dividend_yield * p.spot * disc_q * norm.cdf(-d1)
        )
        rho = -p.strike * p.time_to_expiry * disc_r * norm.cdf(-d2)

    return Greeks(delta=delta, gamma=gamma, vega=vega, theta=theta, rho=rho)
