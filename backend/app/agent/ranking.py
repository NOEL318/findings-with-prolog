"""Función de decisión f(s,m) y sus términos: sim, rel_pref, div, penal_lat."""
from __future__ import annotations
import numpy as np
from app.agent.weights import Weights


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    na = np.linalg.norm(a)
    nb = np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def rel_pref(preferences: dict, movie: dict) -> float:
    fav = set(preferences["favorite_genres"])
    genres = set(movie["genres"])
    genre_match = len(fav & genres) / len(fav) if fav else 0.0

    lang_match = 1.0 if movie["language"] == preferences["language"] else 0.0

    y = movie["year"]
    if preferences["year_min"] <= y <= preferences["year_max"]:
        year_match = 1.0
    else:
        delta = min(abs(y - preferences["year_min"]), abs(y - preferences["year_max"]))
        year_match = max(0.0, 1.0 - delta / 10.0)

    return (genre_match + lang_match + year_match) / 3.0


def diversity(movie: dict, already: list[dict]) -> float:
    if not already:
        return 1.0
    sims = [cosine_similarity(movie["embedding"], a["embedding"]) for a in already]
    return float(max(0.0, 1.0 - max(sims)))


def penal_latency(t: float, budget: float = 300.0) -> float:
    if t <= budget:
        return 0.0
    return float(min(1.0, (t - budget) / 100.0))


def score(sim: float, rel: float, div: float, lat_pen: float, weights: Weights) -> float:
    return weights.w1 * sim + weights.w2 * rel + weights.w3 * div - weights.w4 * lat_pen
