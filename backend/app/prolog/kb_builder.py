"""Genera assertz dinámicos para Prolog desde una lista de películas."""
from __future__ import annotations


def _quote_atom(s: str) -> str:
    """Convierte un string a un atom Prolog válido."""
    return "'" + s.replace("'", "\\'") + "'"


def build_candidato_facts(
    movies: list[dict],
    watched_ids: set[str],
) -> list[str]:
    """Devuelve la lista de strings 'assertz(candidato(...))' listos para ejecutar."""
    facts = []
    for m in movies:
        genres = "[" + ",".join(_quote_atom(g) for g in m["genres"]) + "]"
        mid = _quote_atom(m["id"])
        lang = _quote_atom(m["language"])
        year = m["year"]
        watched = "yes" if m["id"] in watched_ids else "no"
        facts.append(f"assertz(candidato({mid}, {genres}, {lang}, {year}, {watched}))")
    return facts


def build_preferencias_fact(
    favorite_genres: list[str],
    language: str,
    year_min: int,
    year_max: int,
) -> str:
    genres = "[" + ",".join(_quote_atom(g) for g in favorite_genres) + "]"
    lang = _quote_atom(language)
    return f"assertz(preferencias({genres}, {lang}, {year_min}, {year_max}))"
