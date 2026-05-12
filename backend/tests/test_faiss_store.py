import numpy as np
from app.vector_store.faiss_store import FaissStore

def test_build_and_search_returns_top_n():
    store = FaissStore(dim=4)
    embeddings = {
        "m1": np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32),
        "m2": np.array([0.0, 1.0, 0.0, 0.0], dtype=np.float32),
        "m3": np.array([0.7, 0.7, 0.0, 0.0], dtype=np.float32),
    }
    store.build(embeddings)
    query = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
    results = store.search(query, top_n=2)
    ids = [mid for mid, _ in results]
    assert ids[0] == "m1"
    assert "m3" in ids[:2]

def test_search_with_filter_ids():
    store = FaissStore(dim=4)
    embeddings = {
        "m1": np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32),
        "m2": np.array([0.0, 1.0, 0.0, 0.0], dtype=np.float32),
        "m3": np.array([0.7, 0.7, 0.0, 0.0], dtype=np.float32),
    }
    store.build(embeddings)
    query = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
    results = store.search(query, top_n=3, filter_ids={"m2", "m3"})
    ids = [mid for mid, _ in results]
    assert "m1" not in ids
    assert set(ids) == {"m2", "m3"}

def test_empty_store_returns_empty():
    store = FaissStore(dim=4)
    store.build({})
    query = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.float32)
    results = store.search(query, top_n=5)
    assert results == []
