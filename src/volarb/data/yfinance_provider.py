from __future__ import annotations

import pandas as pd

from .base import DataProvider


class YFinanceProvider(DataProvider):
    """Free daily OHLC data via yfinance. Good for demos/CI; not tick-accurate."""

    def get_ohlc(self, ticker: str, start: str, end: str) -> pd.DataFrame:
        import yfinance as yf

        df = yf.download(ticker, start=start, end=end, progress=False, auto_adjust=False)
        if df.empty:
            raise ValueError(f"No data returned for {ticker} between {start} and {end}")
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df = df.rename(columns=str.lower)[["open", "high", "low", "close", "volume"]]
        df.index.name = "date"
        return df.sort_index()
