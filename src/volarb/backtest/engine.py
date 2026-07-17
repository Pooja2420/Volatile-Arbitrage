"""
Portfolio-level backtest: turns a vol signal series into a sequence of
delta-hedged option trades and stitches their P&L into an equity curve.

Simplified but realistic trade lifecycle: whenever the signal direction
changes (or a position expires), close the current trade and, if the new
direction is non-flat, open a new ATM option expiring `holding_days` later
at the then-prevailing spot, using the period's realized-vol estimate as
a stand-in for the market's implied vol (since we don't have a live
options chain in the free-data path — see data/ for swapping in a real
IV surface from WRDS/OptionMetrics).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from .hedging import HedgeConfig, simulate_delta_hedge
from ..volatility.signals import Direction


@dataclass(frozen=True)
class BacktestConfig:
    holding_days: int = 21          # ~1 trading month per option trade
    rate: float = 0.04
    dividend_yield: float = 0.0
    hedge_cfg: HedgeConfig = HedgeConfig()


def run_backtest(
    spot: pd.Series,
    iv: pd.Series,
    signal: pd.DataFrame,   # output of volatility.signals.generate_signal
    cfg: BacktestConfig = BacktestConfig(),
) -> pd.DataFrame:
    """
    Returns a DataFrame indexed by date with columns: total_pnl (per-trade,
    cumulative within trade), equity (cumulative across all trades),
    direction, in_trade (bool).
    """
    dates = signal.index
    equity_records = []
    running_equity = 0.0

    i = 0
    while i < len(dates):
        direction = signal["direction"].iloc[i]
        if direction == Direction.FLAT:
            equity_records.append({"date": dates[i], "pnl_step": 0.0, "equity": running_equity, "direction": "flat"})
            i += 1
            continue

        entry_date = dates[i]
        expiry_idx = min(i + cfg.holding_days, len(dates) - 1)
        expiry_date = dates[expiry_idx]
        if expiry_date <= entry_date or entry_date not in spot.index:
            i += 1
            continue

        strike = float(spot.loc[entry_date])  # ATM
        entry_vol = float(iv.loc[entry_date]) if entry_date in iv.index else float(iv.dropna().iloc[0])
        is_long = direction == Direction.LONG_VOL

        try:
            trade_df = simulate_delta_hedge(
                underlying_path=spot,
                strike=strike,
                entry_date=entry_date,
                expiry_date=expiry_date,
                entry_iv=max(entry_vol, 1e-3),
                rate=cfg.rate,
                is_call=True,
                is_long=is_long,
                dividend_yield=cfg.dividend_yield,
                hedge_cfg=cfg.hedge_cfg,
            )
        except ValueError:
            i += 1
            continue

        prev_pnl = 0.0
        for dt, row in trade_df.iterrows():
            step_pnl = row["total_pnl"] - prev_pnl
            running_equity += step_pnl
            equity_records.append({
                "date": dt, "pnl_step": step_pnl, "equity": running_equity,
                "direction": str(direction),
            })
            prev_pnl = row["total_pnl"]

        i = expiry_idx + 1  # move past this trade's window

    return pd.DataFrame(equity_records).drop_duplicates(subset="date").set_index("date")
