"""Wrapper del modelo de embeddings + FakeEncoder determinista para tests."""
from __future__ import annotations
import hashlib
import numpy as np

_real_encoder = None


class FakeEncoder:
    """Encoder determinista para tests: hash(text) -> vector normalizado."""

    def __init__(self, dim: int = 384):
        self.dim = dim

    def encode(self, text: str) -> np.ndarray:
        h = hashlib.sha256(text.encode("utf-8")).digest()
        repeats = (self.dim * 4 // len(h)) + 1
        raw = (h * repeats)[: self.dim * 4]
        ints = np.frombuffer(raw, dtype=np.int32).astype(np.float32)
        norm = np.linalg.norm(ints)
        return ints / norm if norm > 0 else ints


class RealEncoder:
    """Wrapper around sentence-transformers/all-MiniLM-L6-v2."""

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer
        self._model = SentenceTransformer(model_name)
        self.dim = self._model.get_sentence_embedding_dimension()

    def encode(self, text: str) -> np.ndarray:
        return self._model.encode(text, normalize_embeddings=True)


def get_encoder(real: bool = True):
    """Devuelve el encoder global (singleton). Si real=False, usa FakeEncoder."""
    global _real_encoder
    if not real:
        return FakeEncoder()
    if _real_encoder is None:
        _real_encoder = RealEncoder()
    return _real_encoder
