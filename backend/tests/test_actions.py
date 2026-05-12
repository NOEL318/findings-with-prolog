import pytest
import numpy as np
from app.agent.actions import a1_recommend_topk
from app.agent.state import State, Preferences
from app.agent.weights import DEFAULT_WEIGHTS

def _make_movie(mid, genres, lang, year, embedding):
    return {
        "id": mid, "title": mid.upper(), "genres": genres,
        "language": lang, "year": year, "synopsis": "...",
        "embedding": np.array(embedding, dtype=np.float32),
    }

def test_a1_returns_k_items():
    movies = [
        _make_movie("m1", ["Sci-Fi"], "en", 2010, [1.0, 0.0, 0.0]),
        _make_movie("m2", ["Sci-Fi"], "en", 2014, [0.9, 0.1, 0.0]),
        _make_movie("m3", ["Sci-Fi"], "en", 2020, [0.0, 1.0, 0.0]),
    ]
    state = State(
        u=np.array([1.0, 0.0, 0.0], dtype=np.float32),
        H=[],
        P=Preferences(favorite_genres=["Sci-Fi"], language="en", year_min=2000, year_max=2025),
        C={m["id"] for m in movies},
        t=0.0,
        k=2,
    )
    result = a1_recommend_topk(state, movies, DEFAULT_WEIGHTS)
    assert len(result.items) == 2
    assert result.items[0].movie_id == "m1"
