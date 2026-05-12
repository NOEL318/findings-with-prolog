"""Endpoint que devuelve las métricas evaluadas sobre un holdout sintético."""
from fastapi import APIRouter

router = APIRouter(tags=["metrics"])


@router.get("/metrics")
def metrics():
    from app.metrics.evaluator import evaluate_on_holdout
    m = evaluate_on_holdout(k=10)
    return {
        "precision_at_k": round(m.precision_at_k, 4),
        "ndcg_at_k": round(m.ndcg_at_k, 4),
        "p95_latency_ms": round(m.p95_latency_ms, 2),
        "catalog_coverage": round(m.catalog_coverage, 4),
        "k": 10,
    }
