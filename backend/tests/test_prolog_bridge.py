from app.prolog.bridge import PrologFilter, PythonFilter

MOVIES = [
    {"id": "m1", "genres": ["Sci-Fi"], "language": "en", "year": 2010},
    {"id": "m2", "genres": ["Romance"], "language": "en", "year": 2010},
    {"id": "m3", "genres": ["Sci-Fi"], "language": "es", "year": 2010},
    {"id": "m4", "genres": ["Sci-Fi"], "language": "en", "year": 1995},
]

PREFS = {"favorite_genres": ["Sci-Fi"], "language": "en", "year_min": 2000, "year_max": 2025}

def test_prolog_filter_returns_compatible_only():
    """Restricciones duras (PDF §5): idioma, año, no-repetir. NO género."""
    f = PrologFilter()
    result = f.filter_candidates(MOVIES, PREFS, watched_ids=set())
    # m1 (sci-fi/en/2010) y m2 (romance/en/2010) sobreviven: ambos idioma=en, año en rango.
    # m3 (sci-fi/es/2010) eliminada por idioma; m4 (sci-fi/en/1995) por año.
    assert result == {"m1", "m2"}

def test_prolog_filter_excludes_watched():
    f = PrologFilter()
    result = f.filter_candidates(MOVIES, PREFS, watched_ids={"m1", "m2"})
    assert result == set()

def test_python_fallback_matches_prolog():
    pf = PythonFilter()
    prolog_result = PrologFilter().filter_candidates(MOVIES, PREFS, watched_ids=set())
    python_result = pf.filter_candidates(MOVIES, PREFS, watched_ids=set())
    assert prolog_result == python_result
