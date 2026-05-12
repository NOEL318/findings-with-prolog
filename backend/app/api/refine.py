"""Búsqueda libre por descripción: rankea TODO el catálogo por similitud al query."""
import time
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.api.recommend import _get_catalog, _get_encoder, _get_session
from app.config import settings
from app.data.models import FeedbackEvent
from app.agent.ranking import cosine_similarity, diversity

router = APIRouter(tags=["refine"])


class RefineIn(BaseModel):
    user_id: str | None = None
    k: int = Field(default=10, gt=0)
    query: str
    diversity_weight: float = Field(default=0.15, ge=0.0, le=1.0)


@router.post("/refine")
def refine(body: RefineIn):
    if not body.query.strip():
        raise HTTPException(400, "Query cannot be empty")

    start = time.perf_counter()
    k = min(body.k, settings.max_k)

    encoder = _get_encoder()
    q_emb = encoder.encode(body.query)

    with _get_session() as s:
        movies = _get_catalog(s)
        watched: set[str] = set()
        if body.user_id:
            feedbacks = s.query(FeedbackEvent).filter_by(profile_id=body.user_id).all()
            watched = {f.movie_id for f in feedbacks}

    candidates = [m for m in movies if m["id"] not in watched]

    sims = [(m, cosine_similarity(q_emb, m["embedding"])) for m in candidates]

    # MMR greedy: balance similitud al query y diversidad con lo ya elegido.
    w_sim = 1.0 - body.diversity_weight
    w_div = body.diversity_weight
    selected: list[dict] = []
    items = []

    remaining = sorted(sims, key=lambda x: x[1], reverse=True)[: max(k * 10, 100)]

    while remaining and len(items) < k:
        best_idx = 0
        best_score = -float("inf")
        best_breakdown = None
        for i, (m, sim) in enumerate(remaining):
            div = diversity(m, selected)
            s_val = w_sim * sim + w_div * div
            if s_val > best_score:
                best_score = s_val
                best_idx = i
                best_breakdown = {"sim": sim, "rel_pref": 0.0, "div": div, "penal_lat": 0.0}

        m, _ = remaining.pop(best_idx)
        selected.append(m)
        items.append({
            "movie_id": m["id"],
            "title": m["title"],
            "score": float(best_score),
            "breakdown": best_breakdown,
            "why": _explain(best_breakdown),
        })

    total_ms = (time.perf_counter() - start) * 1000.0

    return {
        "items": items,
        "weights_used": {"w1": w_sim, "w2": 0.0, "w3": w_div, "w4": 0.0},
        "state_snapshot": {
            "latency_ms": round(total_ms, 2),
            "candidates_after_filter": len(candidates),
            "history_size": len(watched),
        },
        "query_used": body.query,
    }


def _explain(breakdown: dict) -> str:
    parts = []
    if breakdown["sim"] > 0.5:
        parts.append("muy parecida a tu búsqueda")
    elif breakdown["sim"] > 0.3:
        parts.append("se relaciona con tu búsqueda")
    if breakdown["div"] > 0.7:
        parts.append("aporta variedad")
    return " · ".join(parts) or "coincidencia parcial"
