"""
Abstract data provider interface. Every provider returns OHLC bars in the
same schema so the rest of the codebase (realized vol, backtest engine)
never needs to know where the data came from.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
import pandas as pd


class DataProvider(ABC):
    @abstractmethod
    def get_ohlc(self, ticker: str, start: str, end: str) -> pd.DataFrame:
        """
        Returns a DataFrame indexed by date (DatetimeIndex) with columns:
        open, high, low, close, volume. Must be sorted ascending by date.
        """
        raise NotImplementedError

    def get_implied_vol_proxy(self, ticker: str, start: str, end: str, window: int = 20) -> pd.Series:
        """
        Default fallback when no real options chain is wired in: uses a
        smoothed, forward-shifted realized vol as an IV proxy so the
        pipeline is runnable end-to-end on free data. Real deployments
        should override this with an actual IV surface (see
        WRDSProvider / OptionMetricsProvider).
        """
        from ..volatility.realized import yang_zhang
        ohlc = self.get_ohlc(ticker, start, end)
        rv = yang_zhang(ohlc, window=window)
        # crude vol-risk-premium proxy: IV tends to run above trailing RV
        return (rv * 1.12).rename("iv_proxy")
