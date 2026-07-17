import pytest
from volarb.pricing.black_scholes import OptionParams, price, greeks


def test_call_price_matches_reference():
    # Classic Hull textbook example: S=42, K=40, r=10%, vol=20%, T=0.5, q=0
    # Reference call price ≈ 4.76
    p = OptionParams(spot=42, strike=40, time_to_expiry=0.5, rate=0.10, vol=0.20, is_call=True)
    assert price(p) == pytest.approx(4.76, abs=0.01)


def test_put_price_matches_reference():
    # Same params, put price ≈ 0.81 (via put-call parity check below too)
    p = OptionParams(spot=42, strike=40, time_to_expiry=0.5, rate=0.10, vol=0.20, is_call=False)
    assert price(p) == pytest.approx(0.81, abs=0.01)


def test_put_call_parity():
    import math
    call = OptionParams(spot=100, strike=105, time_to_expiry=1.0, rate=0.03, vol=0.25, is_call=True)
    put = OptionParams(spot=100, strike=105, time_to_expiry=1.0, rate=0.03, vol=0.25, is_call=False)
    c, pu = price(call), price(put)
    lhs = c - pu
    rhs = call.spot - call.strike * math.exp(-call.rate * call.time_to_expiry)
    assert lhs == pytest.approx(rhs, abs=1e-6)


def test_call_delta_bounds():
    p = OptionParams(spot=100, strike=100, time_to_expiry=1.0, rate=0.02, vol=0.3, is_call=True)
    g = greeks(p)
    assert 0 <= g.delta <= 1
    assert g.gamma > 0
    assert g.vega > 0


def test_put_delta_bounds():
    p = OptionParams(spot=100, strike=100, time_to_expiry=1.0, rate=0.02, vol=0.3, is_call=False)
    g = greeks(p)
    assert -1 <= g.delta <= 0


def test_deep_itm_call_delta_near_one():
    p = OptionParams(spot=200, strike=50, time_to_expiry=0.5, rate=0.02, vol=0.2, is_call=True)
    assert greeks(p).delta > 0.98


def test_deep_otm_call_delta_near_zero():
    p = OptionParams(spot=50, strike=200, time_to_expiry=0.5, rate=0.02, vol=0.2, is_call=True)
    assert greeks(p).delta < 0.02


def test_price_increases_with_vol():
    low = OptionParams(spot=100, strike=100, time_to_expiry=1.0, rate=0.02, vol=0.1, is_call=True)
    high = OptionParams(spot=100, strike=100, time_to_expiry=1.0, rate=0.02, vol=0.4, is_call=True)
    assert price(high) > price(low)


def test_invalid_params_raise():
    with pytest.raises(ValueError):
        price(OptionParams(spot=100, strike=100, time_to_expiry=0, rate=0.02, vol=0.2, is_call=True))
