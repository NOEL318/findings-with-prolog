"""Evaluador con métricas del PDF: Precision@k, nDCG@k, latencia p95, cobertura."""
from __future__ import annotations
import time
import math
from dataclasses import dataclass
import numpy as np

from app.config import settings
from app.data.db import make_engine, make_session_factory
from app.data.models import Profile, Movie
from app.embeddings.encoder import get_encoder
from app.agent.state import State, Preferences
from app.agent.actions import a1_recommend_topk
from app.agent.weights import DEFAULT_WEIGHTS
from app.prolog.bridge import get_filter


@dataclass
class Metrics:
    precision_at_k: float
    ndcg_at_k: float
    p95_latency_ms: float
    catalog_coverage: float


def _ndcg(relevances: list[int]) -> float:
    dcg = sum(rel / math.log2(i + 2) for i, rel in enumerate(relevances))
    ideal = sorted(relevances, reverse=True)
    idcg = sum(rel / math.log2(i + 2) for i, rel in enumerate(ideal))
    return dcg / idcg if idcg > 0 else 0.0


def _relevant_for(profile: Profile, movie: Movie) -> bool:
    return (
        bool(set(profile.favorite_genres) & set(movie.genres))
        and profile.year_min <= movie.year <= profile.year_max
        and movie.language == profile.language
    )


def evaluate_on_holdout(k: int = 10) -> Metrics:
    engine = make_engine(settings.db_path)
    SessionLocal = make_session_factory(engine)
    encoder = get_encoder()
    filt = get_filter()

    with SessionLocal() as s:
        profiles = s.query(Profile).all()
        movies_db = s.query(Movie).all()

    movies = [
        {
            "id": m.id, "title": m.title, "genres": m.genres,
            "language": m.language, "year": m.year, "synopsis": m.synopsis,
            "embedding": np.array(m.embedding, dtype=np.float32),
        } for m in movies_db
    ]

    precisions, ndcgs, latencies = [], [], []
    seen_ids: set[str] = set()

    for profile in profiles:
        relevant = {m.id for m in movies_db if _relevant_for(profile, m)}
        if not relevant:
            continue

        u = encoder.encode(profile.description)
        prefs = {
            "favorite_genres": profile.favorite_genres,
            "language": profile.language,
            "year_min": profile.year_min,
            "year_max": profile.year_max,
        }
        movies_for_filter = [
            {"id": m["id"], "genres": m["genres"], "language": m["language"], "year": m["year"]}
            for m in movies
        ]
        candidates = filt.filter_candidates(movies_for_filter, prefs, watched_ids=set())
        if not candidates:
            continue

        state = State(
            u=u, H=[], P=Preferences(**prefs),
            C=candidates, t=0.0, k=k,
        )

        result = None
        for _ in range(5):
            t0 = time.perf_counter()
            result = a1_recommend_topk(state, movies, DEFAULT_WEIGHTS)
            latencies.append((time.perf_counter() - t0) * 1000.0)

        rec_ids = [it.movie_id for it in result.items]
        seen_ids.update(rec_ids)

        hits = [1 if mid in relevant else 0 for mid in rec_ids]
        precisions.append(sum(hits) / len(hits) if hits else 0.0)
        ndcgs.append(_ndcg(hits))

    return Metrics(
        precision_at_k=float(np.mean(precisions)) if precisions else 0.0,
        ndcg_at_k=float(np.mean(ndcgs)) if ndcgs else 0.0,
        p95_latency_ms=float(np.percentile(latencies, 95)) if latencies else 0.0,
        catalog_coverage=len(seen_ids) / len(movies) if movies else 0.0,
    )
