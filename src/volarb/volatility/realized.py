"""
Realized volatility estimators from OHLC price data.

Close-to-close is the naive baseline (uses only closes, ~5x less efficient
than range-based estimators). Parkinson, Garman-Klass, and Yang-Zhang use
the high/low/open/close range, which captures intraday information the
naive estimator throws away. Yang-Zhang additionally handles overnight
jumps and is drift-independent, making it the practitioner standard.

All functions expect a DataFrame with columns: open, high, low, close,
and return an annualized volatility (float), or a rolling annualized
series if `window` is given.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

TRADING_DAYS = 252


def close_to_close(df: pd.DataFrame, window: int | None = None) -> pd.Series | float:
    log_ret = np.log(df["close"] / df["close"].shift(1))
    if window is None:
        return float(log_ret.std(ddof=1) * np.sqrt(TRADING_DAYS))
    return log_ret.rolling(window).std(ddof=1) * np.sqrt(TRADING_DAYS)


def parkinson(df: pd.DataFrame, window: int | None = None) -> pd.Series | float:
    hl = np.log(df["high"] / df["low"]) ** 2
    factor = 1.0 / (4.0 * np.log(2.0))
    if window is None:
        return float(np.sqrt(factor * hl.mean() * TRADING_DAYS))
    return np.sqrt(factor * hl.rolling(window).mean() * TRADING_DAYS)


def garman_klass(df: pd.DataFrame, window: int | None = None) -> pd.Series | float:
    log_hl = np.log(df["high"] / df["low"]) ** 2
    log_co = np.log(df["close"] / df["open"]) ** 2
    term = 0.5 * log_hl - (2 * np.log(2) - 1) * log_co
    if window is None:
        return float(np.sqrt(term.mean() * TRADING_DAYS))
    return np.sqrt(term.rolling(window).mean() * TRADING_DAYS)


def yang_zhang(df: pd.DataFrame, window: int = 20) -> pd.Series | float:
    """
    Yang-Zhang (2000) estimator. Combines overnight, open-to-close, and
    Rogers-Satchell range variance with the empirically optimal weight k.
    """
    log_oc = np.log(df["open"] / df["close"].shift(1))          # overnight
    log_co = np.log(df["close"] / df["open"])                    # open->close
    log_hc = np.log(df["high"] / df["close"])
    log_ho = np.log(df["high"] / df["open"])
    log_lc = np.log(df["low"] / df["close"])
    log_lo = np.log(df["low"] / df["open"])
    rs = log_hc * log_ho + log_lc * log_lo  # Rogers-Satchell term

    def _rolling_var(s: pd.Series, n: int) -> pd.Series:
        return s.rolling(n).var(ddof=1)

    n = window
    k = 0.34 / (1.34 + (n + 1) / (n - 1))

    var_o = _rolling_var(log_oc, n)
    var_c = _rolling_var(log_co, n)
    var_rs = rs.rolling(n).mean()

    var_yz = var_o + k * var_c + (1 - k) * var_rs
    return np.sqrt(var_yz * TRADING_DAYS)
