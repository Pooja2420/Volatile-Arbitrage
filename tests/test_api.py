import os
import numpy as np
import pandas as pd
import pytest


@pytest.fixture(scope="module", autouse=True)
def setup_env(tmp_path_factory):
    from passlib.context import CryptContext
    ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")
    os.environ["SECRET_KEY"] = "test-secret"
    os.environ["DEMO_USERNAME"] = "analyst"
    os.environ["DEMO_PASSWORD_HASH"] = ctx.hash("test-pass-123")
    os.environ["DEFAULT_DATA_PROVIDER"] = "csv"

    data_dir = tmp_path_factory.mktemp("csvdata")
    rng = np.random.default_rng(11)
    n = 300
    vol = 0.3
    dt = 1 / 252
    log_ret = rng.normal(-0.5 * vol**2 * dt, vol * np.sqrt(dt), n)
    close = 100 * np.exp(np.cumsum(log_ret))
    open_ = np.roll(close, 1)
    open_[0] = 100
    high = np.maximum(open_, close) * 1.005
    low = np.minimum(open_, close) * 0.995
    dates = pd.date_range("2022-01-03", periods=n, freq="B")
    df = pd.DataFrame({"date": dates, "open": open_, "high": high, "low": low, "close": close, "volume": 1_000_000})
    df.to_csv(data_dir / "TEST.csv", index=False)
    os.environ["CSV_DATA_DIR"] = str(data_dir)
    yield


@pytest.fixture
def client(setup_env):
    # Import after env vars are set so pydantic-settings picks them up fresh.
    from volarb.config import Settings
    import volarb.config as config_module
    config_module.settings = Settings()

    import importlib
    import volarb.api.auth as auth_module
    importlib.reload(auth_module)
    import volarb.api.routers.backtest as backtest_module
    importlib.reload(backtest_module)
    import volarb.api.main as main_module
    importlib.reload(main_module)

    from fastapi.testclient import TestClient
    return TestClient(main_module.app)


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_login_success(client):
    r = client.post("/auth/token", data={"username": "analyst", "password": "test-pass-123"})
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_failure(client):
    r = client.post("/auth/token", data={"username": "analyst", "password": "wrong"})
    assert r.status_code == 401


def test_backtest_requires_auth(client):
    r = client.post("/backtest/run", json={"ticker": "TEST", "start": "2022-01-01", "end": "2023-01-01"})
    assert r.status_code == 401


def test_backtest_run_with_valid_token(client):
    login = client.post("/auth/token", data={"username": "analyst", "password": "test-pass-123"})
    token = login.json()["access_token"]
    r = client.post(
        "/backtest/run",
        json={"ticker": "TEST", "start": "2022-01-01", "end": "2023-01-01", "lookback": 30, "holding_days": 10},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200, r.text
    body = r.json()
    assert "summary" in body and "equity_curve" in body
    assert "sharpe" in body["summary"]


def test_price_endpoint_validation(client):
    r = client.post("/market/price", json={"spot": -1, "strike": 100, "time_to_expiry": 0.5, "vol": 0.2})
    assert r.status_code == 422  # negative spot rejected by pydantic Field(gt=0)


def test_price_endpoint_success(client):
    r = client.post("/market/price", json={"spot": 100, "strike": 100, "time_to_expiry": 0.5, "vol": 0.2, "rate": 0.03})
    assert r.status_code == 200
    body = r.json()
    assert body["price"] > 0
    assert 0 <= body["delta"] <= 1
