"""Las 5 acciones del agente: a1..a5. Cada una es una función pura sobre State."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np

from app.agent.state import State
from app.agent.weights import Weights
from app.agent.ranking import cosine_similarity, rel_pref, diversity, penal_latency, score


@dataclass
class RankedItem:
    movie_id: str
    title: str
    score: float
    breakdown: dict
    why: str


@dataclass
class RecommendResult:
    items: list[RankedItem]
    weights_used: Weights
    candidates_after_filter: int


def a1_recommend_topk(
    state: State,
    movies: list[dict],
    weights: Weights,
) -> RecommendResult:
    """
    a1: rankea state.C por f(s,m) y devuelve top state.k.
    `movies` es la lista completa del catálogo (incluye embeddings).
    """
    movies_by_id = {m["id"]: m for m in movies}
    candidates = [movies_by_id[mid] for mid in state.C if mid in movies_by_id]

    prefs_dict = {
        "favorite_genres": state.P.favorite_genres,
        "language": state.P.language,
        "year_min": state.P.year_min,
        "year_max": state.P.year_max,
    }

    selected: list[dict] = []
    ranked: list[RankedItem] = []

    remaining = list(candidates)
    while remaining and len(ranked) < state.k:
        best = None
        best_score = -float("inf")
        best_breakdown = None
        for m in remaining:
            sim = cosine_similarity(state.u, m["embedding"])
            rel = rel_pref(prefs_dict, m)
            div = diversity(m, selected)
            lat = penal_latency(state.t)
            s = score(sim, rel, div, lat, weights)
            if s > best_score:
                best_score = s
                best = m
                best_breakdown = {"sim": sim, "rel_pref": rel, "div": div, "penal_lat": lat}
        ranked.append(RankedItem(
            movie_id=best["id"],
            title=best["title"],
            score=best_score,
            breakdown=best_breakdown,
            why=_explain(best_breakdown),
        ))
        selected.append(best)
        remaining.remove(best)

    return RecommendResult(
        items=ranked,
        weights_used=weights,
        candidates_after_filter=len(candidates),
    )


def _explain(breakdown: dict) -> str:
    parts = []
    if breakdown["sim"] > 0.7:
        parts.append("alta similitud con tu historial")
    if breakdown["rel_pref"] > 0.8:
        parts.append("encaja con tus preferencias")
    if breakdown["div"] > 0.7:
        parts.append("diversifica la lista")
    return " · ".join(parts) or "ranking compuesto"


def a2_refine_query(u: np.ndarray, query_embedding: np.ndarray, alpha: float = 0.3) -> np.ndarray:
    """a2: u' = u + alpha * emb(q)."""
    new_u = u + alpha * query_embedding
    norm = np.linalg.norm(new_u)
    return new_u / norm if norm > 0 else new_u


def a4_update_profile(
    u: np.ndarray,
    new_movie_embedding: np.ndarray,
    rating: float,
    learning_rate: float = 0.1,
) -> np.ndarray:
    """a4: empuja u hacia (rating > 3) o aleja (rating < 3) de la película recién calificada."""
    direction = 1.0 if rating >= 3 else -1.0
    delta = learning_rate * direction * (rating / 5.0) * new_movie_embedding
    new_u = u + delta
    norm = np.linalg.norm(new_u)
    return new_u / norm if norm > 0 else new_u
