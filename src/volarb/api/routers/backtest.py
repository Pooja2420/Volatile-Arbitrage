from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ...data import YFinanceProvider, CSVProvider
from ...volatility.realized import yang_zhang
from ...volatility.signals import SignalConfig, generate_signal
from ...backtest.engine import BacktestConfig, run_backtest
from ...backtest.metrics import summary as compute_summary
from ...config import settings
from ..auth import get_current_user
from ..schemas import BacktestRequest, BacktestResponse, BacktestSummary, EquityPoint

router = APIRouter(prefix="/backtest", tags=["backtest"])


def _get_provider():
    if settings.default_data_provider == "csv":
        return CSVProvider(settings.csv_data_dir)
    if settings.default_data_provider == "wrds":
        from ...data import WRDSProvider
        return WRDSProvider()
    return YFinanceProvider()


@router.post("/run", response_model=BacktestResponse, dependencies=[Depends(get_current_user)])
def run(req: BacktestRequest) -> BacktestResponse:
    provider = _get_provider()
    try:
        ohlc = provider.get_ohlc(req.ticker, req.start, req.end)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Data provider error: {e}")

    if len(ohlc) < req.lookback + req.rv_window + 5:
        raise HTTPException(status_code=422, detail="Not enough bars in the requested date range for this lookback/window.")

    spot = ohlc["close"]
    rv = yang_zhang(ohlc, window=req.rv_window)
    iv_proxy = provider.get_implied_vol_proxy(req.ticker, req.start, req.end, window=req.rv_window)
    iv_proxy = iv_proxy.reindex(rv.index).interpolate()

    sig = generate_signal(iv_proxy, rv, SignalConfig(
        lookback=req.lookback, entry_z=req.entry_z, exit_z=req.exit_z,
    ))
    if sig.empty:
        raise HTTPException(status_code=422, detail="No signal could be generated for the given range/parameters.")

    bt_cfg = BacktestConfig(holding_days=req.holding_days)
    equity_df = run_backtest(spot, iv_proxy, sig, bt_cfg)
    if equity_df.empty:
        raise HTTPException(status_code=422, detail="Backtest produced no trades for the given parameters.")

    stats = compute_summary(equity_df["equity"], capital_base=req.capital_base)

    points = [
        EquityPoint(date=str(dt.date()), equity=float(row["equity"]), direction=str(row["direction"]))
        for dt, row in equity_df.iterrows()
    ]
    return BacktestResponse(summary=BacktestSummary(**stats), equity_curve=points)
