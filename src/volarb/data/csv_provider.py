from __future__ import annotations

from pathlib import Path
import pandas as pd

from .base import DataProvider


class CSVProvider(DataProvider):
    """
    Loads OHLC data from a local CSV directory: expects one file per ticker
    named `{ticker}.csv` with columns date,open,high,low,close,volume.
    """

    def __init__(self, data_dir: str | Path):
        self.data_dir = Path(data_dir)

    def get_ohlc(self, ticker: str, start: str, end: str) -> pd.DataFrame:
        path = self.data_dir / f"{ticker}.csv"
        if not path.exists():
            raise FileNotFoundError(f"No CSV found for {ticker} at {path}")
        df = pd.read_csv(path, parse_dates=["date"]).set_index("date").sort_index()
        return df.loc[start:end]
