"""Endpoint principal del agente: a1 recomendar_topk."""
import time
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
import numpy as np

from app.config import settings
from app.data.db import make_engine, make_session_factory
from app.data.models import Profile, Movie, FeedbackEvent
from app.embeddings.encoder import get_encoder
from app.embeddings.user_vector import compute_user_vector
from app.agent.state import State, Preferences
from app.agent.actions import a1_recommend_topk, a2_refine_query
from app.agent.weights import Weights, DEFAULT_WEIGHTS
from app.prolog.bridge import get_filter

router = APIRouter(tags=["recommend"])

_engine = None
_Session = None
_filter = None
_encoder = None
_catalog_cache: Optional[list[dict]] = None
_catalog_cache_count: int = 0


def _get_session():
    global _engine, _Session
    if _engine is None:
        _engine = make_engine(settings.db_path)
        _Session = make_session_factory(_engine)
    return _Session()


def _get_filter():
    global _filter
    if _filter is None:
        _filter = get_filter()
    return _filter


def _get_encoder():
    global _encoder
    if _encoder is None:
        _encoder = get_encoder()
    return _encoder


def _get_catalog(session) -> list[dict]:
    """Catálogo cacheado en memoria; se reconstruye si cambia el COUNT de movies."""
    global _catalog_cache, _catalog_cache_count
    current_count = session.query(Movie).count()
    if _catalog_cache is None or current_count != _catalog_cache_count:
        movies_db = session.query(Movie).all()
        _catalog_cache = [
            {
                "id": m.id, "title": m.title, "genres": m.genres,
                "language": m.language, "year": m.year, "synopsis": m.synopsis,
                "embedding": np.array(m.embedding, dtype=np.float32),
            } for m in movies_db
        ]
        _catalog_cache_count = current_count
    return _catalog_cache


def invalidate_catalog_cache():
    global _catalog_cache, _catalog_cache_count
    _catalog_cache = None
    _catalog_cache_count = 0


class WeightsIn(BaseModel):
    w1: float
    w2: float
    w3: float
    w4: float


class RecommendIn(BaseModel):
    user_id: str
    k: int = Field(default=10, gt=0)
    query: Optional[str] = None
    weights: Optional[WeightsIn] = None


class RankedItemOut(BaseModel):
    movie_id: str
    title: str
    score: float
    breakdown: dict
    why: str


class RecommendOut(BaseModel):
    items: list[RankedItemOut]
    weights_used: dict
    state_snapshot: dict


@router.post("/recommend", response_model=RecommendOut)
def recommend(body: RecommendIn):
    start = time.perf_counter()
    k = min(body.k, settings.max_k)

    with _get_session() as s:
        profile = s.query(Profile).filter_by(id=body.user_id).one_or_none()
        if profile is None:
            raise HTTPException(404, f"Profile '{body.user_id}' not found")

        movies = _get_catalog(s)
        feedbacks = s.query(FeedbackEvent).filter_by(profile_id=body.user_id).all()
        history = [(f.movie_id, f.rating, f.timestamp.isoformat()) for f in feedbacks]
        watched = {mid for mid, _, _ in history}

    movie_embeddings = {m["id"]: m["embedding"] for m in movies}

    encoder = _get_encoder()

    if not history:
        u = encoder.encode(profile.description)
    else:
        u = compute_user_vector(
            [(mid, r) for mid, r, _ in history],
            movie_embeddings,
            encoder=encoder,
            fallback_text=profile.description,
        )

    if body.query:
        q_emb = encoder.encode(body.query)
        u = a2_refine_query(u, q_emb)

    prefs_dict = {
        "favorite_genres": profile.favorite_genres,
        "language": profile.language,
        "year_min": profile.year_min,
        "year_max": profile.year_max,
    }
    candidates = _get_filter().filter_candidates(
        [{"id": m["id"], "genres": m["genres"], "language": m["language"], "year": m["year"]} for m in movies],
        prefs_dict,
        watched,
    )

    if not candidates:
        raise HTTPException(409, "No candidates after filtering — try relaxing preferences")

    elapsed_so_far = (time.perf_counter() - start) * 1000.0
    state = State(
        u=u,
        H=history,
        P=Preferences(**prefs_dict),
        C=candidates,
        t=elapsed_so_far,
        k=k,
    )

    weights = DEFAULT_WEIGHTS if body.weights is None else Weights(**body.weights.model_dump()).normalized()
    result = a1_recommend_topk(state, movies, weights)

    total_ms = (time.perf_counter() - start) * 1000.0

    return RecommendOut(
        items=[
            RankedItemOut(
                movie_id=item.movie_id, title=item.title, score=item.score,
                breakdown=item.breakdown, why=item.why,
            ) for item in result.items
        ],
        weights_used={"w1": weights.w1, "w2": weights.w2, "w3": weights.w3, "w4": weights.w4},
        state_snapshot={
            "latency_ms": round(total_ms, 2),
            "candidates_after_filter": len(candidates),
            "history_size": len(history),
        },
    )
