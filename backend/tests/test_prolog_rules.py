import pytest
from pathlib import Path
from pyswip import Prolog

RULES_PL = str(Path(__file__).resolve().parent.parent / "app" / "prolog" / "rules.pl")


@pytest.fixture
def prolog():
    # pyswip usa un único intérprete Prolog global — limpiamos ANTES de cada
    # test (no sólo después) para no heredar hechos de tests previos.
    p = Prolog()
    p.consult(RULES_PL)
    list(p.query("retractall(candidato(_,_,_,_,_))"))
    list(p.query("retractall(preferencias(_,_,_,_))"))
    yield p
    list(p.query("retractall(candidato(_,_,_,_,_))"))
    list(p.query("retractall(preferencias(_,_,_,_))"))

def test_compatible_filters_by_language(prolog):
    list(prolog.query("assertz(candidato(m1, ['Sci-Fi'], en, 2010, no))"))
    list(prolog.query("assertz(candidato(m2, ['Sci-Fi'], es, 2010, no))"))
    list(prolog.query("assertz(preferencias(['Sci-Fi'], en, 2000, 2025))"))
    results = list(prolog.query("compatible(M)"))
    ids = {str(r["M"]) for r in results}
    assert ids == {"m1"}

def test_compatible_excludes_watched(prolog):
    list(prolog.query("assertz(candidato(m1, ['Sci-Fi'], en, 2010, yes))"))
    list(prolog.query("assertz(candidato(m2, ['Sci-Fi'], en, 2010, no))"))
    list(prolog.query("assertz(preferencias(['Sci-Fi'], en, 2000, 2025))"))
    results = list(prolog.query("compatible(M)"))
    ids = {str(r["M"]) for r in results}
    assert ids == {"m2"}

def test_compatible_year_range(prolog):
    list(prolog.query("assertz(candidato(m1, ['Sci-Fi'], en, 1995, no))"))
    list(prolog.query("assertz(candidato(m2, ['Sci-Fi'], en, 2015, no))"))
    list(prolog.query("assertz(preferencias(['Sci-Fi'], en, 2000, 2025))"))
    results = list(prolog.query("compatible(M)"))
    ids = {str(r["M"]) for r in results}
    assert ids == {"m2"}

def test_compatible_does_not_filter_by_genre(prolog):
    """El género es preferencia BLANDA (PDF §5). Una película de Drama debe
    seguir siendo candidato aunque el usuario prefiera Sci-Fi — la diversidad
    en el ranker decide si la promueve (ver caso Whiplash en PDF §6)."""
    list(prolog.query("assertz(candidato(m1, ['Drama'], en, 2010, no))"))
    list(prolog.query("assertz(candidato(m2, ['Sci-Fi','Drama'], en, 2010, no))"))
    list(prolog.query("assertz(preferencias(['Sci-Fi'], en, 2000, 2025))"))
    results = list(prolog.query("compatible(M)"))
    ids = {str(r["M"]) for r in results}
    assert ids == {"m1", "m2"}
