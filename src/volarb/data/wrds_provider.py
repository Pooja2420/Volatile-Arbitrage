"""
WRDS (Wharton Research Data Services) provider.

Wire this in if you have WRDS access — this is where a real project
should pull actual implied vol surfaces (OptionMetrics IvyDB) rather than
the realized-vol proxy used by the free-data path. Credentials are read
from environment variables only; never hardcode them.

Requires: pip install wrds
WRDS_USERNAME must be set; wrds.Connection() will prompt for a password
or use a pgpass file the first time, per WRDS's own auth flow.
"""
from __future__ import annotations

import os
import pandas as pd

from .base import DataProvider


class WRDSProvider(DataProvider):
    def __init__(self):
        self._conn = None

    def _connect(self):
        if self._conn is not None:
            return self._conn
        try:
            import wrds
        except ImportError as e:
            raise ImportError(
                "wrds package not installed. Run: pip install wrds"
            ) from e
        username = os.environ.get("WRDS_USERNAME")
        if not username:
            raise EnvironmentError(
                "Set WRDS_USERNAME in your environment (see .env.example). "
                "Never hardcode WRDS credentials in source."
            )
        self._conn = wrds.Connection(wrds_username=username)
        return self._conn

    def get_ohlc(self, ticker: str, start: str, end: str) -> pd.DataFrame:
        conn = self._connect()
        # CRSP daily stock file — adjust query to your WRDS library access.
        query = f"""
            SELECT date, openprc AS open, askhi AS high, bidlo AS low,
                   prc AS close, vol AS volume
            FROM crsp.dsf
            WHERE permno = (SELECT permno FROM crsp.stocknames WHERE ticker = '{ticker}' LIMIT 1)
              AND date BETWEEN '{start}' AND '{end}'
            ORDER BY date
        """
        df = conn.raw_sql(query, date_cols=["date"])
        return df.set_index("date").sort_index()

    def get_implied_vol_surface(self, ticker: str, date: str) -> pd.DataFrame:
        """
        Pulls the OptionMetrics IvyDB implied vol surface (standardized
        deltas/tenors) for a given ticker and date. Requires OptionMetrics
        subscription within your WRDS access.
        """
        conn = self._connect()
        query = f"""
            SELECT date, days, delta, impl_volatility AS iv, cp_flag
            FROM optionm.vsurfd{date[:4]}
            WHERE secid = (SELECT secid FROM optionm.securd WHERE ticker = '{ticker}' LIMIT 1)
              AND date = '{date}'
        """
        return conn.raw_sql(query, date_cols=["date"])
