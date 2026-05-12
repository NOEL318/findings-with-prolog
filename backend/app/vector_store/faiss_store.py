"""Wrapper de FAISS para búsqueda por similitud coseno (inner product en vectores normalizados)."""
from __future__ import annotations
import numpy as np
import faiss


class FaissStore:
    """Vector store con índice plano (suficiente para catálogos <100k)."""

    def __init__(self, dim: int):
        self.dim = dim
        self._index = None
        self._ids: list[str] = []

    def build(self, embeddings: dict[str, np.ndarray]):
        if not embeddings:
            self._index = None
            self._ids = []
            return
        self._ids = list(embeddings.keys())
        matrix = np.stack([embeddings[mid] for mid in self._ids]).astype(np.float32)
        faiss.normalize_L2(matrix)
        self._index = faiss.IndexFlatIP(self.dim)
        self._index.add(matrix)

    def search(
        self,
        query: np.ndarray,
        top_n: int,
        filter_ids: set[str] | None = None,
    ) -> list[tuple[str, float]]:
        if self._index is None or self._index.ntotal == 0:
            return []
        q = query.astype(np.float32).reshape(1, -1).copy()
        faiss.normalize_L2(q)
        k = top_n if filter_ids is None else min(top_n * 5, self._index.ntotal)
        scores, idxs = self._index.search(q, k)
        results = []
        for score, idx in zip(scores[0], idxs[0]):
            if idx == -1:
                continue
            mid = self._ids[idx]
            if filter_ids is not None and mid not in filter_ids:
                continue
            results.append((mid, float(score)))
            if len(results) >= top_n:
                break
        return results
