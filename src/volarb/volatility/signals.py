"""
Signal generation for volatility arbitrage: implied vol vs. realized vol.

Core thesis: implied vol (market's forward-looking price of variance) tends
to overstate subsequently realized vol (the "volatility risk premium"). The
signal z-scores the IV-RV spread against its own recent history so it's
adaptive to the current vol regime rather than using a fixed threshold.
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

import numpy as np
import pandas as pd


class Direction(str, Enum):
    LONG_VOL = "long_vol"      # IV cheap vs RV -> buy gamma, delta-hedge
    SHORT_VOL = "short_vol"    # IV rich vs RV -> sell gamma, delta-hedge
    FLAT = "flat"


@dataclass(frozen=True)
class SignalConfig:
    lookback: int = 60          # window for z-scoring the spread
    entry_z: float = 1.0        # |z| above this opens a position
    exit_z: float = 0.25        # |z| below this flattens


def iv_rv_spread(iv: pd.Series, rv: pd.Series) -> pd.Series:
    return (iv - rv).dropna()


def zscore(spread: pd.Series, lookback: int) -> pd.Series:
    mu = spread.rolling(lookback).mean()
    sigma = spread.rolling(lookback).std(ddof=1)
    return (spread - mu) / sigma


def generate_signal(iv: pd.Series, rv: pd.Series, cfg: SignalConfig = SignalConfig()) -> pd.DataFrame:
    """
    Returns a DataFrame indexed like iv/rv with columns:
      spread, zscore, direction, position (float in [-1, 1], sized by |z|
      capped at 2 std beyond entry, i.e. simple linear scaling not a hard
      +-1 flag, since real books size vol positions rather than binary flip).
    """
    spread = iv_rv_spread(iv, rv)
    z = zscore(spread, cfg.lookback)

    # NOTE: work with plain python strings (not the str-subclassed Direction
    # enum) throughout the pandas pipeline. pandas' .replace()/.where() do
    # substring-aware matching on str-like objects in some versions, which
    # silently corrupts Enum values mixed into an object-dtype Series.
    FLAT, SHORT, LONG = "flat", "short_vol", "long_vol"

    raw = pd.Series(FLAT, index=z.index, dtype=object)
    raw[z > cfg.entry_z] = SHORT     # IV rich -> sell vol
    raw[z < -cfg.entry_z] = LONG     # IV cheap -> buy vol
    raw[z.abs() < cfg.exit_z] = FLAT

    # forward-fill direction between entry_z and exit_z bands (hysteresis)
    held = raw.mask(raw == FLAT, np.nan).ffill()
    in_band = z.abs() < cfg.exit_z
    direction_str = held.where(~in_band, FLAT).fillna(FLAT)

    # NOTE: the direction column is kept as plain strings ("flat",
    # "short_vol", "long_vol"), not Direction enum instances. Modern pandas
    # infers a native string dtype for object columns holding str-subclassed
    # Enums and re-stringifies each value via the default Enum.__str__
    # ("Direction.SHORT_VOL") instead of its value, silently breaking
    # equality checks against Direction members. Since Direction subclasses
    # str, `direction_str == Direction.SHORT_VOL` still works correctly
    # downstream without needing enum instances in the column.
    direction = direction_str

    raw_size = (z.abs() - cfg.entry_z).clip(lower=0) / cfg.entry_z
    position_mag = raw_size.clip(upper=1.0)
    sign = np.where(direction_str == SHORT, -1, np.where(direction_str == LONG, 1, 0))
    position = pd.Series(sign, index=z.index) * position_mag.reindex(z.index).fillna(0)

    out = pd.DataFrame({
        "spread": spread.reindex(z.index),
        "zscore": z,
        "direction": direction,
        "position": position,
    })
    return out.dropna(subset=["zscore"])
