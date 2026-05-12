import pytest
from app.agent.weights import Weights, DEFAULT_WEIGHTS

def test_default_weights_match_pdf():
    w = DEFAULT_WEIGHTS
    assert w.w1 == pytest.approx(0.60)
    assert w.w2 == pytest.approx(0.20)
    assert w.w3 == pytest.approx(0.15)
    assert w.w4 == pytest.approx(0.05)

def test_weights_normalize_to_sum_one():
    w = Weights(w1=2, w2=2, w3=2, w4=2).normalized()
    assert w.w1 + w.w2 + w.w3 + w.w4 == pytest.approx(1.0)
    assert w.w1 == pytest.approx(0.25)

def test_weights_clamp_negative_to_zero():
    w = Weights(w1=1.0, w2=-0.5, w3=0.5, w4=0.0).normalized()
    assert w.w2 == 0.0
    assert w.w1 + w.w2 + w.w3 + w.w4 == pytest.approx(1.0)

def test_weights_all_zero_falls_back_to_defaults():
    w = Weights(w1=0, w2=0, w3=0, w4=0).normalized()
    assert (w.w1, w.w2, w.w3, w.w4) == (DEFAULT_WEIGHTS.w1, DEFAULT_WEIGHTS.w2, DEFAULT_WEIGHTS.w3, DEFAULT_WEIGHTS.w4)
