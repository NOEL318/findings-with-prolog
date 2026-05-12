import pytest
import numpy as np
from app.agent.ranking import (
    cosine_similarity, rel_pref, diversity, penal_latency, score
)
from app.agent.weights import Weights

def test_cosine_similarity_unit_vectors():
    a = np.array([1.0, 0.0, 0.0])
    b = np.array([1.0, 0.0, 0.0])
    assert cosine_similarity(a, b) == pytest.approx(1.0)
    c = np.array([0.0, 1.0, 0.0])
    assert cosine_similarity(a, c) == pytest.approx(0.0)

def test_rel_pref_full_match():
    movie = {"genres": ["Sci-Fi"], "language": "en", "year": 2015}
    prefs = {"favorite_genres": ["Sci-Fi"], "language": "en", "year_min": 2000, "year_max": 2025}
    assert rel_pref(prefs, movie) == pytest.approx(1.0)

def test_rel_pref_genre_only_match():
    movie = {"genres": ["Sci-Fi", "Drama"], "language": "en", "year": 1995}
    prefs = {"favorite_genres": ["Sci-Fi"], "language": "en", "year_min": 2000, "year_max": 2025}
    r = rel_pref(prefs, movie)
    assert 0.5 <= r < 1.0

def test_diversity_first_item_full():
    movie = {"id": "m1", "embedding": np.array([1.0, 0.0])}
    assert diversity(movie, already=[]) == pytest.approx(1.0)

def test_diversity_drops_with_similar_already_recommended():
    m_new = {"id": "m2", "embedding": np.array([1.0, 0.0])}
    m_old = {"id": "m1", "embedding": np.array([1.0, 0.0])}
    d = diversity(m_new, already=[m_old])
    assert d == pytest.approx(0.0, abs=1e-6)

def test_penal_latency_below_budget_zero():
    assert penal_latency(t=200.0, budget=300.0) == 0.0

def test_penal_latency_above_budget_increases():
    assert penal_latency(t=400.0, budget=300.0) == pytest.approx(1.0)
    assert penal_latency(t=350.0, budget=300.0) == pytest.approx(0.5)

def test_score_formula_matches_pdf():
    w = Weights(w1=0.60, w2=0.20, w3=0.15, w4=0.05)
    s = score(sim=0.82, rel=1.00, div=0.40, lat_pen=0.0, weights=w)
    expected = 0.60*0.82 + 0.20*1.00 + 0.15*0.40 - 0.05*0.0
    assert s == pytest.approx(expected)
