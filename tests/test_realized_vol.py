import numpy as np
import pandas as pd
import pytest

from volarb.volatility.realized import close_to_close, parkinson, garman_klass, yang_zhang


@pytest.fixture
def synthetic_ohlc():
    """Simulate GBM daily bars with a known annualized vol to sanity-check estimators."""
    rng = np.random.default_rng(42)
    n = 500
    true_vol = 0.25
    dt = 1 / 252
    mu = 0.05

    log_ret = rng.normal((mu - 0.5 * true_vol**2) * dt, true_vol * np.sqrt(dt), n)
    close = 100 * np.exp(np.cumsum(log_ret))
    open_ = np.roll(close, 1)
    open_[0] = 100.0

    # synthesize intraday range consistent with the same vol (rough but adequate for a sanity test)
    intraday_vol = true_vol * np.sqrt(dt) * 0.6
    high = np.maximum(open_, close) * (1 + np.abs(rng.normal(0, intraday_vol, n)))
    low = np.minimum(open_, close) * (1 - np.abs(rng.normal(0, intraday_vol, n)))

    dates = pd.date_range("2022-01-01", periods=n, freq="B")
    return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close}, index=dates), true_vol


def test_close_to_close_reasonable(synthetic_ohlc):
    df, true_vol = synthetic_ohlc
    est = close_to_close(df)
    assert est == pytest.approx(true_vol, rel=0.25)


def test_parkinson_reasonable(synthetic_ohlc):
    df, true_vol = synthetic_ohlc
    est = parkinson(df)
    assert est > 0
    assert est == pytest.approx(true_vol, rel=0.5)


def test_garman_klass_reasonable(synthetic_ohlc):
    df, true_vol = synthetic_ohlc
    est = garman_klass(df)
    assert est > 0


def test_yang_zhang_rolling_shape(synthetic_ohlc):
    df, _ = synthetic_ohlc
    est = yang_zhang(df, window=20)
    assert isinstance(est, pd.Series)
    assert len(est) == len(df)
    assert est.dropna().gt(0).all()


def test_estimators_are_positive(synthetic_ohlc):
    df, _ = synthetic_ohlc
    for fn in (close_to_close, parkinson, garman_klass):
        assert fn(df) > 0
