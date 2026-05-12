from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_get_profile_existing():
    r = client.get("/profile/scifi-fan")
    assert r.status_code == 200
    body = r.json()
    assert body["id"] == "scifi-fan"
    assert "Sci-Fi" in body["favorite_genres"]


def test_get_profile_unknown():
    r = client.get("/profile/no-existe")
    assert r.status_code == 404


def test_recommend_returns_k_items():
    body = {"user_id": "scifi-fan", "k": 3}
    r = client.post("/recommend", json=body)
    assert r.status_code == 200
    data = r.json()
    assert len(data["items"]) <= 3
    assert "weights_used" in data
    assert "state_snapshot" in data


def test_recommend_invalid_k_zero():
    r = client.post("/recommend", json={"user_id": "scifi-fan", "k": 0})
    assert r.status_code == 422


def test_recommend_unknown_user_404():
    r = client.post("/recommend", json={"user_id": "no-existe", "k": 5})
    assert r.status_code == 404


def test_recommend_k_clamped_to_max():
    r = client.post("/recommend", json={"user_id": "scifi-fan", "k": 999})
    assert r.status_code == 200
    data = r.json()
    assert len(data["items"]) <= 50


def test_refine_updates_query_and_returns_new_top():
    body = {"user_id": "scifi-fan", "k": 3, "query": "viajes en el tiempo"}
    r = client.post("/refine", json=body)
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert "query_used" in data
    assert data["query_used"] == "viajes en el tiempo"


def test_filter_returns_candidate_ids():
    body = {"user_id": "scifi-fan"}
    r = client.post("/filter", json=body)
    assert r.status_code == 200
    data = r.json()
    assert "candidates" in data
    assert all(isinstance(x, str) for x in data["candidates"])


def test_feedback_creates_event():
    body = {"user_id": "scifi-fan", "movie_id": "m2", "rating": 5}
    r = client.post("/feedback", json=body)
    assert r.status_code == 200
    assert r.json()["created"] is True


def test_feedback_unknown_movie_400():
    body = {"user_id": "scifi-fan", "movie_id": "no-existe", "rating": 5}
    r = client.post("/feedback", json=body)
    assert r.status_code == 400


def test_feedback_invalid_rating_422():
    body = {"user_id": "scifi-fan", "movie_id": "m2", "rating": 10}
    r = client.post("/feedback", json=body)
    assert r.status_code == 422


def test_metrics_endpoint_returns_dict():
    r = client.get("/metrics")
    assert r.status_code == 200
    data = r.json()
    assert "precision_at_k" in data
    assert "ndcg_at_k" in data
    assert "p95_latency_ms" in data
    assert "catalog_coverage" in data
    assert data["k"] == 10
