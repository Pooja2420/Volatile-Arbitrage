import numpy as np
import pandas as pd
import pytest

from volarb.volatility.signals import SignalConfig, Direction, generate_signal


@pytest.fixture
def iv_rv_pair():
    rng = np.random.default_rng(3)
    n = 200
    dates = pd.date_range("2023-01-02", periods=n, freq="B")
    rv = pd.Series(0.2 + 0.05 * np.sin(np.linspace(0, 6, n)) + rng.normal(0, 0.01, n), index=dates)
    iv = (rv.rolling(10).mean() * 1.15).rename("iv")
    return iv, rv


def test_direction_values_are_only_valid_enum_members(iv_rv_pair):
    """
    Regression test: pandas can silently corrupt str-subclassed Enum values
    stored in an object column (via .replace(), or via automatic string-dtype
    inference re-stringifying with Enum.__str__ instead of .value) into
    things like 'Dire' or 'Direction.SHORT_VOL' instead of 'short_vol'. Every
    value in the direction column must equal a genuine Direction member and
    must not contain the literal class-repr artifact "Direction.".
    """
    iv, rv = iv_rv_pair
    sig = generate_signal(iv, rv, SignalConfig(lookback=30))
    values = set(sig["direction"].unique())
    assert values <= {Direction.FLAT, Direction.SHORT_VOL, Direction.LONG_VOL}
    assert not any("Direction." in str(v) for v in values), f"corrupted enum repr leaked into values: {values}"


def test_signal_shape_matches_zscore(iv_rv_pair):
    iv, rv = iv_rv_pair
    sig = generate_signal(iv, rv, SignalConfig(lookback=30))
    assert set(sig.columns) == {"spread", "zscore", "direction", "position"}
    assert sig["position"].between(-1, 1).all()


def test_entry_threshold_triggers_direction():
    dates = pd.date_range("2023-01-02", periods=100, freq="B")
    # construct a spread that spikes well above the rolling mean+std partway through
    rv = pd.Series(0.2, index=dates)
    iv = rv.copy()
    spike_dates = dates[60:70]
    iv.loc[spike_dates] = 0.6  # IV spikes rich relative to RV -> should trigger SHORT_VOL
    sig = generate_signal(iv, rv, SignalConfig(lookback=30, entry_z=1.0, exit_z=0.25))
    hit_dates = sig.index.intersection(spike_dates)
    assert len(hit_dates) > 0
    assert (sig.loc[hit_dates, "direction"] == Direction.SHORT_VOL).any()
