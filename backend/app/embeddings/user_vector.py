"""Cálculo del vector u del usuario a partir de su historial."""
from __future__ import annotations
import numpy as np


def compute_user_vector(
    history: list[tuple[str, float]],
    movie_embeddings: dict[str, np.ndarray],
    encoder,
    fallback_text: str,
) -> np.ndarray:
    """
    u = promedio ponderado por rating de los embeddings de las películas vistas.
    Si history está vacío o ninguna película es conocida, usa encoder.encode(fallback_text).
    """
    known = [(mid, r) for mid, r in history if mid in movie_embeddings]
    if not known:
        return encoder.encode(fallback_text)

    weights = np.array([r for _, r in known], dtype=np.float32)
    weights = weights / weights.sum()
    vecs = np.stack([movie_embeddings[mid] for mid, _ in known])
    u = (vecs * weights[:, None]).sum(axis=0)
    norm = np.linalg.norm(u)
    return u / norm if norm > 0 else u
