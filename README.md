# VolArb — Implied vs. Realized Volatility Arbitrage

A full-stack quant research and trading system: implied-vs-realized volatility
signal generation, a delta-hedged options backtesting engine, a FastAPI
service layer with JWT auth, and a React dashboard. Built to demonstrate the
combination most vol/derivatives desks screen for — correct options math,
disciplined software engineering, and a working end-to-end system, not just a
notebook.

## Why this strategy

Selling implied volatility and delta-hedging it (or buying it, when IV is
cheap) is the canonical "volatility risk premium" trade, and IV-vs-RV
reasoning shows up constantly in quant interviews across trading, research,
and quant-dev roles — it's the fastest way to demonstrate you understand
Black-Scholes as a *hedging* model, not just a pricing formula, and that you
can reason about gamma P&L, not just implied-vol level.

## Architecture

```
volarb/
├── src/volarb/
│   ├── pricing/        Black-Scholes pricing, Greeks, implied-vol solver
│   ├── volatility/     Realized-vol estimators (CC, Parkinson, GK, Yang-Zhang),
│   │                   IV-RV z-score signal generator
│   ├── backtest/       Delta-hedge P&L simulator, portfolio backtest engine,
│   │                   Sharpe/Sortino/drawdown metrics
│   ├── data/           Pluggable provider interface: yfinance (free),
│   │                   CSV, WRDS/OptionMetrics (stub — bring your own creds)
│   ├── api/             FastAPI app: JWT auth, pricing + backtest endpoints
│   └── config.py        Settings from environment (pydantic-settings)
├── tests/                26+ pytest tests: reference-value validation,
│                         round-trip solver checks, API integration tests
├── frontend/             React + Vite + Tailwind dashboard
├── Dockerfile.backend / Dockerfile.frontend / docker-compose.yml
└── .github/workflows/ci.yml
```

## The trade, precisely

1. **Signal**: estimate realized vol from OHLC bars (Yang-Zhang estimator —
   handles overnight jumps and is drift-independent), compare it to implied
   vol, and z-score the spread against its own trailing history so the signal
   adapts to the prevailing vol regime instead of using a fixed threshold.
2. **Entry**: `|z| > entry_z` → sell vol (IV rich) or buy vol (IV cheap).
   Hysteresis band (`exit_z`) prevents flip-flopping near the threshold.
3. **Execution**: open an ATM option, delta-hedge it daily (configurable
   rehedge frequency) with transaction costs, hold to a fixed horizon.
4. **P&L**: separated into an option leg and a hedge leg — the sum is the
   textbook long/short-gamma P&L, which is positive on average precisely
   when realized vol diverges from the vol you were marked at.

## Getting started

### Backend

```bash
pip install -e ".[dev]"
cp .env.example .env
# Generate a secret key and demo password hash (see comments in .env.example)
uvicorn volarb.api.main:app --reload
```

Visit `http://localhost:8000/docs` for interactive API docs.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env   # point VITE_API_URL at your backend
npm run dev
```

### Docker (both services)

```bash
cp .env.example .env   # fill in SECRET_KEY and DEMO_PASSWORD_HASH
docker compose up --build
```

### Tests

```bash
pytest tests/ -v --cov=volarb
```

36 tests, ~85% coverage, including Black-Scholes prices checked against
Hull's textbook reference values and an implied-vol solver round-trip test
across a wide vol range (5%–120%).

## Data sources

- **Free path (default)**: `YFinanceProvider` pulls daily OHLC bars. Since
  free daily data has no options chain, implied vol is proxied by a smoothed,
  scaled realized vol (`DataProvider.get_implied_vol_proxy`) — clearly marked
  as a stand-in, not a real IV surface.
- **CSV path**: point `CSVProvider` at a directory of `{ticker}.csv` files —
  useful for backtesting against data you already have.
- **WRDS path**: `WRDSProvider` is a real, runnable stub for OptionMetrics
  IvyDB implied-vol surfaces and CRSP daily bars, gated behind
  `WRDS_USERNAME` in the environment (never hardcoded). Swap this in for a
  real backtest and the rest of the pipeline — signal, backtest engine,
  API, frontend — needs no changes, since everything downstream only depends
  on the `DataProvider` interface.

## Engineering choices worth calling out in an interview

- **Separation of pricing and simulation**: `pricing/` has zero pandas
  dependency (pure math, dataclasses) so it's trivially unit-testable against
  known values; `backtest/` composes it over time series.
- **P&L accounting correctness**: the delta-hedge engine tracks the hedge
  leg's cash flows explicitly rather than assuming a closed-form result,
  so transaction costs and discrete rehedging error show up naturally in
  the output — this is where most toy vol-arb backtests quietly cheat.
- **Auth fails closed**: if `DEMO_PASSWORD_HASH` isn't set, login is
  rejected rather than falling back to an open endpoint.
- **A real regression test for a real bug**: `tests/test_signals.py`
  documents and guards against a genuine issue hit while building this —
  pandas re-stringifying a `str`-subclassed `Enum` via its default
  `__str__` when inferring a native string dtype, silently corrupting
  signal labels. Worth reading if you want a concrete "tell me about a bug
  you found" interview answer.

## Known simplifications (be ready to discuss these)

- ATM strike only per trade; no smile/skew modeling.
- Free-data IV proxy is not a real implied-vol surface — see the WRDS path.
- Single-name equity/ETF options only; no dispersion or cross-asset legs.
- No position sizing beyond linear z-score scaling; no portfolio-level risk
  limits or margin modeling.

These are deliberate scope cuts, not oversights — call them out proactively.
