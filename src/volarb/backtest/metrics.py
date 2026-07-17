"""Standard performance metrics for a P&L / equity curve."""
from __future__ import annotations

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def daily_returns_from_equity(equity: pd.Series, capital_base: float) -> pd.Series:
    """Convert dollar P&L equity curve to simple returns on a fixed capital base."""
    pnl_diff = equity.diff().fillna(equity.iloc[0])
    return pnl_diff / capital_base


def sharpe_ratio(returns: pd.Series, risk_free: float = 0.0) -> float:
    excess = returns - risk_free / TRADING_DAYS
    if excess.std(ddof=1) == 0:
        return 0.0
    return float(np.sqrt(TRADING_DAYS) * excess.mean() / excess.std(ddof=1))


def sortino_ratio(returns: pd.Series, risk_free: float = 0.0) -> float:
    excess = returns - risk_free / TRADING_DAYS
    downside = excess[excess < 0]
    dd = downside.std(ddof=1)
    if dd == 0 or np.isnan(dd):
        return 0.0
    return float(np.sqrt(TRADING_DAYS) * excess.mean() / dd)


def max_drawdown(equity: pd.Series) -> float:
    running_max = equity.cummax()
    drawdown = equity - running_max
    return float(drawdown.min())


def cagr(returns: pd.Series) -> float:
    cumulative = (1 + returns).prod()
    n_years = len(returns) / TRADING_DAYS
    if n_years <= 0:
        return 0.0
    return float(cumulative ** (1 / n_years) - 1)


def summary(equity: pd.Series, capital_base: float = 100_000.0) -> dict:
    returns = daily_returns_from_equity(equity, capital_base)
    return {
        "total_pnl": float(equity.iloc[-1] - equity.iloc[0]) if len(equity) else 0.0,
        "sharpe": sharpe_ratio(returns),
        "sortino": sortino_ratio(returns),
        "max_drawdown": max_drawdown(equity),
        "cagr": cagr(returns),
        "n_days": int(len(equity)),
    }
