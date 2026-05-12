import numpy as np
from app.embeddings.encoder import FakeEncoder
from app.embeddings.user_vector import compute_user_vector

def test_user_vector_empty_history_uses_fallback():
    enc = FakeEncoder(dim=8)
    fallback_text = "fan de sci-fi"
    expected = enc.encode(fallback_text)
    result = compute_user_vector(history=[], movie_embeddings={}, encoder=enc, fallback_text=fallback_text)
    np.testing.assert_array_equal(result, expected)

def test_user_vector_weighted_average_by_rating():
    enc = FakeEncoder(dim=4)
    movie_embeddings = {
        "m1": np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32),
        "m2": np.array([0.0, 1.0, 0.0, 0.0], dtype=np.float32),
    }
    history = [("m1", 5.0), ("m2", 1.0)]
    result = compute_user_vector(history, movie_embeddings, encoder=enc, fallback_text="x")
    expected_unnorm = np.array([5/6, 1/6, 0.0, 0.0], dtype=np.float32)
    expected = expected_unnorm / np.linalg.norm(expected_unnorm)
    np.testing.assert_allclose(result, expected, atol=1e-6)

def test_user_vector_skips_unknown_movies():
    enc = FakeEncoder(dim=4)
    movie_embeddings = {"m1": np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)}
    history = [("m1", 5.0), ("m_unknown", 5.0)]
    result = compute_user_vector(history, movie_embeddings, encoder=enc, fallback_text="x")
    expected = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
    np.testing.assert_allclose(result, expected, atol=1e-6)
