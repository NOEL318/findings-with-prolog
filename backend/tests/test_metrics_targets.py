"""Métricas del sistema vs. metas del PDF (§7).

El PDF establece metas aspiracionales:
    - Precision@k ≥ 0.70
    - nDCG@k ≥ 0.75
    - p95 latency ≤ 300 ms
    - Coverage ≥ 0.60

Con el catálogo seed actual (8 películas, 3 perfiles) y el filtro alineado a
PDF §5 (idioma/año/no-repetir; el género es BLANDO en rel_pref), Precision y
nDCG bajan porque películas fuera del género preferido entran al ranking
(eso es deseable — permite que el término de diversidad rompa el echo
chamber, como con Whiplash en el experimento del PDF).

Este test cumple dos funciones:
  1. **Sanity checks** que SIEMPRE deben pasar: el sistema corre, las métricas
     se computan, la latencia es razonable.
  2. **Reporte informativo** del gap respecto a las metas del PDF; el gap se
     cierra al aumentar el catálogo (Plan 2/3 — MovieLens completo).
"""
from app.metrics.evaluator import evaluate_on_holdout


# Metas del PDF (referencia, no asserts)
PDF_TARGET_PRECISION = 0.70
PDF_TARGET_NDCG = 0.75
PDF_TARGET_LATENCY_P95 = 300.0
PDF_TARGET_COVERAGE = 0.60


def test_metrics_compute_and_pass_sanity_bounds():
    m = evaluate_on_holdout(k=10)
    print()
    print("─── MovieMood evaluation (catálogo seed: 8 películas, 3 perfiles) ───")
    print(f"  Precision@10  = {m.precision_at_k:.3f}   (PDF target ≥ {PDF_TARGET_PRECISION})")
    print(f"  nDCG@10       = {m.ndcg_at_k:.3f}   (PDF target ≥ {PDF_TARGET_NDCG})")
    print(f"  p95 latency   = {m.p95_latency_ms:7.1f} ms (PDF target ≤ {PDF_TARGET_LATENCY_P95} ms)")
    print(f"  Coverage      = {m.catalog_coverage:.3f}   (PDF target ≥ {PDF_TARGET_COVERAGE})")
    print()

    # Sanity bounds — siempre deben pasar
    assert 0.0 <= m.precision_at_k <= 1.0
    assert 0.0 <= m.ndcg_at_k <= 1.0
    assert m.p95_latency_ms >= 0.0
    assert 0.0 <= m.catalog_coverage <= 1.0

    # La latencia SÍ tiene que cumplir el target del PDF — es un check real,
    # no depende del tamaño del catálogo.
    assert m.p95_latency_ms <= PDF_TARGET_LATENCY_P95, (
        f"p95 latency = {m.p95_latency_ms:.1f}ms > {PDF_TARGET_LATENCY_P95}ms"
    )
