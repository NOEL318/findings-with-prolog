"""Catálogo: listado paginado de películas + estadísticas agregadas."""
from collections import Counter
from itertools import combinations
from fastapi import APIRouter, Query
from pydantic import BaseModel

from app.config import settings
from app.data.db import make_engine, make_session_factory
from app.data.models import Movie

router = APIRouter(tags=["catalog"])

_engine = None
_Session = None


def _get_session():
    global _engine, _Session
    if _engine is None:
        _engine = make_engine(settings.db_path)
        _Session = make_session_factory(_engine)
    return _Session()


class MovieListItem(BaseModel):
    id: str
    title: str
    year: int
    genres: list[str]
    language: str


class MoviesPage(BaseModel):
    items: list[MovieListItem]
    page: int
    page_size: int
    total: int
    total_pages: int


@router.get("/movies", response_model=MoviesPage)
def list_movies(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=200),
    q: str | None = Query(None, description="Búsqueda por título (substring)"),
    genre: str | None = Query(None, description="Filtrar por género"),
):
    with _get_session() as s:
        query = s.query(Movie)
        if q:
            query = query.filter(Movie.title.ilike(f"%{q}%"))
        # genre filter is JSON-aware via Python (genres es JSON list)
        rows = query.order_by(Movie.year.desc(), Movie.title).all()

        if genre:
            rows = [m for m in rows if genre in (m.genres or [])]

        total = len(rows)
        start = (page - 1) * page_size
        end = start + page_size
        page_rows = rows[start:end]

        return MoviesPage(
            items=[
                MovieListItem(
                    id=m.id, title=m.title, year=m.year,
                    genres=m.genres or [], language=m.language,
                ) for m in page_rows
            ],
            page=page,
            page_size=page_size,
            total=total,
            total_pages=max(1, (total + page_size - 1) // page_size),
        )


class GenreCount(BaseModel):
    genre: str
    count: int


class DecadeCount(BaseModel):
    decade: int
    count: int


class LanguageCount(BaseModel):
    language: str
    count: int


class GenrePairCount(BaseModel):
    pair: str
    count: int


class CatalogStats(BaseModel):
    total_movies: int
    total_genres: int
    year_min: int
    year_max: int
    by_genre: list[GenreCount]
    by_decade: list[DecadeCount]
    by_language: list[LanguageCount]
    top_genre_pairs: list[GenrePairCount]


@router.get("/catalog/stats", response_model=CatalogStats)
def catalog_stats():
    with _get_session() as s:
        rows = s.query(Movie.genres, Movie.year, Movie.language).all()

    genre_counter: Counter[str] = Counter()
    decade_counter: Counter[int] = Counter()
    lang_counter: Counter[str] = Counter()
    pair_counter: Counter[tuple[str, str]] = Counter()
    years = []

    for genres, year, language in rows:
        gs = genres or []
        for g in gs:
            genre_counter[g] += 1
        if year and year > 0:
            decade_counter[(year // 10) * 10] += 1
            years.append(year)
        lang_counter[language or "unknown"] += 1
        for a, b in combinations(sorted(set(gs)), 2):
            pair_counter[(a, b)] += 1

    return CatalogStats(
        total_movies=len(rows),
        total_genres=len(genre_counter),
        year_min=min(years) if years else 0,
        year_max=max(years) if years else 0,
        by_genre=[
            GenreCount(genre=g, count=c)
            for g, c in genre_counter.most_common(20)
        ],
        by_decade=sorted(
            [DecadeCount(decade=d, count=c) for d, c in decade_counter.items()],
            key=lambda x: x.decade,
        ),
        by_language=[
            LanguageCount(language=l, count=c)
            for l, c in lang_counter.most_common()
        ],
        top_genre_pairs=[
            GenrePairCount(pair=f"{a} + {b}", count=c)
            for (a, b), c in pair_counter.most_common(12)
        ],
    )
