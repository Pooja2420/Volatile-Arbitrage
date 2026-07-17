"""
Delta-hedged option P&L engine.

Simulates holding a single option position (long or short) and rehedging
delta at a fixed frequency using the underlying, with transaction costs.
This isolates the vol P&L: a long-gamma position rehedged discretely earns
money proportional to (realized_var - implied_var) up to hedging error,
which is exactly the trade this project targets.

Cash-flow accounting: `cash` tracks all proceeds/outlays from hedge trades
only (the option leg's P&L is tracked separately via option_pnl). Since
hedge_shares starts at 0 and every trade updates cash by -traded*spot minus
costs, `hedge_pnl(t) = cash(t) + hedge_shares(t) * spot(t)` is exactly the
mark-to-market P&L of the hedge leg with no anchoring needed.
"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from ..pricing.black_scholes import OptionParams, price, greeks


@dataclass(frozen=True)
class HedgeConfig:
    rehedge_every: int = 1              # rehedge every N bars (1 = daily)
    transaction_cost_bps: float = 1.0   # cost per unit notional traded, in bps
    contract_multiplier: int = 100


def simulate_delta_hedge(
    underlying_path: pd.Series,      # spot prices, DatetimeIndex
    strike: float,
    entry_date: pd.Timestamp,
    expiry_date: pd.Timestamp,
    entry_iv: float,
    rate: float,
    is_call: bool,
    is_long: bool,
    dividend_yield: float = 0.0,
    hedge_cfg: HedgeConfig = HedgeConfig(),
) -> pd.DataFrame:
    """
    Returns a DataFrame with per-bar option value, hedge position, cash,
    and cumulative P&L for one delta-hedged option trade held to expiry
    (or last available bar). Vol P&L logic: we hold the option at a FIXED
    entry_iv (the position's marked vol doesn't change), so option_pnl is
    driven purely by spot moving through the smile/theta decay, while the
    hedge leg P&L captures the realized-path gamma income. Their sum is the
    classic long/short-gamma P&L used to express an IV-vs-RV view.
    """
    path = underlying_path.loc[entry_date:expiry_date]
    if len(path) < 2:
        raise ValueError("underlying_path must span at least 2 bars between entry and expiry")

    sign = 1 if is_long else -1
    mult = hedge_cfg.contract_multiplier
    cost_rate = hedge_cfg.transaction_cost_bps / 1e4

    records = []
    cash = 0.0
    hedge_shares = 0.0
    option_entry_value = None

    for i, (dt, spot) in enumerate(path.items()):
        t_remaining = max((expiry_date - dt).days / 365.0, 1e-6)
        params = OptionParams(
            spot=spot, strike=strike, time_to_expiry=t_remaining,
            rate=rate, vol=entry_iv, dividend_yield=dividend_yield, is_call=is_call,
        )
        opt_value = price(params)
        delta = greeks(params).delta

        should_hedge = (option_entry_value is None) or (i % hedge_cfg.rehedge_every == 0) or (i == len(path) - 1)
        if should_hedge:
            # Target hedge offsets our option delta exposure: long option -> short delta*mult shares.
            target_hedge_shares = -sign * delta * mult
            traded = target_hedge_shares - hedge_shares
            cash -= traded * spot
            cash -= abs(traded) * spot * cost_rate
            hedge_shares = target_hedge_shares

        if option_entry_value is None:
            option_entry_value = opt_value

        option_pnl = sign * (opt_value - option_entry_value) * mult
        hedge_pnl = cash + hedge_shares * spot

        records.append({
            "date": dt, "spot": spot, "option_value": opt_value, "delta": delta,
            "hedge_shares": hedge_shares, "cash": cash,
            "option_pnl": option_pnl, "hedge_pnl": hedge_pnl,
            "total_pnl": option_pnl + hedge_pnl,
        })

    return pd.DataFrame(records).set_index("date")
