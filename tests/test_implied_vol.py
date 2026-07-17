import pytest
from volarb.pricing.black_scholes import OptionParams, price
from volarb.pricing.implied_vol import implied_vol


@pytest.mark.parametrize("true_vol", [0.05, 0.15, 0.3, 0.6, 1.2])
def test_round_trip_recovers_vol(true_vol):
    p = OptionParams(spot=100, strike=95, time_to_expiry=0.75, rate=0.03, vol=true_vol, is_call=True)
    market_price = price(p)
    recovered = implied_vol(market_price, p, initial_guess=0.3)
    assert recovered == pytest.approx(true_vol, abs=1e-4)


def test_round_trip_put():
    p = OptionParams(spot=100, strike=110, time_to_expiry=0.5, rate=0.02, vol=0.35, is_call=False)
    market_price = price(p)
    recovered = implied_vol(market_price, p, initial_guess=0.3)
    assert recovered == pytest.approx(0.35, abs=1e-4)


def test_arbitrage_violation_raises():
    p = OptionParams(spot=100, strike=90, time_to_expiry=0.5, rate=0.02, vol=0.2, is_call=True)
    with pytest.raises(ValueError):
        implied_vol(market_price=5.0, params=p)  # below intrinsic (10)


def test_negative_price_raises():
    p = OptionParams(spot=100, strike=100, time_to_expiry=0.5, rate=0.02, vol=0.2, is_call=True)
    with pytest.raises(ValueError):
        implied_vol(market_price=-1.0, params=p)
