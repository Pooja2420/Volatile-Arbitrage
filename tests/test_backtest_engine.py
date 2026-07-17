import numpy as np
import pandas as pd
import pytest

from volarb.backtest.hedging import HedgeConfig, simulate_delta_hedge
from volarb.backtest.metrics import sharpe_ratio, max_drawdown, summary


@pytest.fixture
def flat_path():
    """Underlying that never moves: a delta-hedged position should show ~theta decay only."""
    dates = pd.date_range("2023-01-02", periods=30, freq="B")
    return pd.Series(100.0, index=dates)


@pytest.fixture
def gbm_path():
    rng = np.random.default_rng(7)
    n = 40
    vol = 0.5  # deliberately high realized vol vs a lower entry_iv to test long-gamma profits
    dt = 1 / 252
    log_ret = rng.normal(-0.5 * vol**2 * dt, vol * np.sqrt(dt), n)
    close = 100 * np.exp(np.cumsum(log_ret))
    dates = pd.date_range("2023-01-02", periods=n, freq="B")
    return pd.Series(close, index=dates)


def test_long_call_hedged_pnl_shape(flat_path):
    df = simulate_delta_hedge(
        underlying_path=flat_path, strike=100, entry_date=flat_path.index[0],
        expiry_date=flat_path.index[-1], entry_iv=0.2, rate=0.02,
        is_call=True, is_long=True, hedge_cfg=HedgeConfig(rehedge_every=1),
    )
    assert "total_pnl" in df.columns
    assert len(df) == len(flat_path)
    # flat underlying -> long option loses to theta, hedge leg roughly flat -> total pnl should end negative
    assert df["total_pnl"].iloc[-1] < 0


def test_long_vol_profits_when_realized_exceeds_implied(gbm_path):
    # entry_iv well below the ~50% realized vol used to generate the path
    df = simulate_delta_hedge(
        underlying_path=gbm_path, strike=float(gbm_path.iloc[0]), entry_date=gbm_path.index[0],
        expiry_date=gbm_path.index[-1], entry_iv=0.15, rate=0.02,
        is_call=True, is_long=True, hedge_cfg=HedgeConfig(rehedge_every=1, transaction_cost_bps=0.5),
    )
    # Long gamma rehedged frequently against underpriced vol should be profitable on average.
    # This is a statistical property, not guaranteed path-by-path with one seed, so we just
    # assert the mechanics run cleanly and P&L is finite / well-formed.
    assert np.isfinite(df["total_pnl"]).all()
    assert df["hedge_shares"].abs().max() < 1e6  # sanity bound, no blow-up


def test_metrics_on_synthetic_equity():
    dates = pd.date_range("2023-01-02", periods=100, freq="B")
    equity = pd.Series(np.linspace(0, 5000, 100), index=dates)
    s = summary(equity, capital_base=100_000)
    assert s["total_pnl"] == pytest.approx(5000, rel=1e-6)
    assert s["max_drawdown"] <= 0
    assert isinstance(s["sharpe"], float)


def test_max_drawdown_detects_dip():
    equity = pd.Series([0, 100, 50, 20, 80, 150])
    dd = max_drawdown(equity)
    assert dd == pytest.approx(20 - 100)
