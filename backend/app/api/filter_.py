"""a3: filtrar_por_preferencia — devuelve IDs aceptados por Prolog."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.config import settings
from app.data.db import make_engine, make_session_factory
from app.data.models import Profile, Movie, FeedbackEvent
from app.prolog.bridge import get_filter

router = APIRouter(tags=["filter"])

_engine = None
_Session = None
_filter = None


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


class FilterIn(BaseModel):
    user_id: str


@router.post("/filter")
def filter_(body: FilterIn):
    with _get_session() as s:
        profile = s.query(Profile).filter_by(id=body.user_id).one_or_none()
        if profile is None:
            raise HTTPException(404, f"Profile '{body.user_id}' not found")
        movies = s.query(Movie).all()
        feedbacks = s.query(FeedbackEvent).filter_by(profile_id=body.user_id).all()
        watched = {f.movie_id for f in feedbacks}

    prefs = {
        "favorite_genres": profile.favorite_genres,
        "language": profile.language,
        "year_min": profile.year_min,
        "year_max": profile.year_max,
    }
    movies_dicts = [
        {"id": m.id, "genres": m.genres, "language": m.language, "year": m.year}
        for m in movies
    ]
    candidates = _get_filter().filter_candidates(movies_dicts, prefs, watched)
    return {"candidates": sorted(candidates), "count": len(candidates)}
