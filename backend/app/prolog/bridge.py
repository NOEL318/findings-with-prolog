"""Bridge de alto nivel a Prolog para filtrado de candidatos. Incluye fallback Python."""
from __future__ import annotations
from pathlib import Path

from app.prolog.kb_builder import build_candidato_facts, build_preferencias_fact

RULES_PATH = Path(__file__).resolve().parent / "rules.pl"


class PrologFilter:
    """Filtrado usando SWI-Prolog vía pyswip."""

    def __init__(self):
        from pyswip import Prolog
        self._Prolog = Prolog
        self._prolog = Prolog()
        self._prolog.consult(str(RULES_PATH))

    def _reset(self):
        list(self._prolog.query("retractall(candidato(_,_,_,_,_))"))
        list(self._prolog.query("retractall(preferencias(_,_,_,_))"))

    def filter_candidates(
        self,
        movies: list[dict],
        preferences: dict,
        watched_ids: set[str],
    ) -> set[str]:
        self._reset()
        for fact in build_candidato_facts(movies, watched_ids):
            list(self._prolog.query(fact))
        list(self._prolog.query(build_preferencias_fact(
            preferences["favorite_genres"],
            preferences["language"],
            preferences["year_min"],
            preferences["year_max"],
        )))
        results = list(self._prolog.query("compatible(M)"))
        return {str(r["M"]) for r in results}


class PythonFilter:
    """Fallback puro Python — espejo de rules.pl.

    Restricciones DURAS (PDF §5): idioma, año en rango, no-repetir.
    El género NO se filtra aquí; es preferencia blanda en agent/ranking.rel_pref.
    """

    def filter_candidates(
        self,
        movies: list[dict],
        preferences: dict,
        watched_ids: set[str],
    ) -> set[str]:
        lang = preferences["language"]
        ymin = preferences["year_min"]
        ymax = preferences["year_max"]
        return {
            m["id"] for m in movies
            if m["id"] not in watched_ids
            and m["language"] == lang
            and ymin <= m["year"] <= ymax
        }


def get_filter(prefer_prolog: bool = True):
    """Devuelve PrologFilter si SWI-Prolog está disponible; PythonFilter si no."""
    if not prefer_prolog:
        return PythonFilter()
    try:
        return PrologFilter()
    except Exception as e:
        import warnings
        warnings.warn(f"Prolog no disponible, usando PythonFilter: {e}")
        return PythonFilter()
