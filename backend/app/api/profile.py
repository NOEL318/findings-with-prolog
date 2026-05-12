"""Endpoints de perfil."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.data.db import make_engine, make_session_factory
from app.data.models import Profile
from app.config import settings

router = APIRouter(prefix="/profile", tags=["profile"])

_engine = None
_Session = None


def _get_session():
    global _engine, _Session
    if _engine is None:
        _engine = make_engine(settings.db_path)
        _Session = make_session_factory(_engine)
    return _Session()


class ProfileOut(BaseModel):
    id: str
    name: str
    description: str
    favorite_genres: list[str]
    language: str
    year_min: int
    year_max: int


class ProfileUpdate(BaseModel):
    favorite_genres: list[str] | None = None
    language: str | None = None
    year_min: int | None = None
    year_max: int | None = None


@router.get("/{profile_id}", response_model=ProfileOut)
def get_profile(profile_id: str):
    with _get_session() as s:
        p = s.query(Profile).filter_by(id=profile_id).one_or_none()
        if p is None:
            raise HTTPException(status_code=404, detail=f"Profile '{profile_id}' not found")
        return ProfileOut(
            id=p.id, name=p.name, description=p.description,
            favorite_genres=p.favorite_genres, language=p.language,
            year_min=p.year_min, year_max=p.year_max,
        )


@router.post("/{profile_id}/update", response_model=ProfileOut)
def update_profile(profile_id: str, body: ProfileUpdate):
    with _get_session() as s:
        p = s.query(Profile).filter_by(id=profile_id).one_or_none()
        if p is None:
            raise HTTPException(status_code=404, detail=f"Profile '{profile_id}' not found")
        if body.favorite_genres is not None:
            p.favorite_genres = body.favorite_genres
        if body.language is not None:
            p.language = body.language
        if body.year_min is not None:
            p.year_min = body.year_min
        if body.year_max is not None:
            p.year_max = body.year_max
        s.commit()
        return ProfileOut(
            id=p.id, name=p.name, description=p.description,
            favorite_genres=p.favorite_genres, language=p.language,
            year_min=p.year_min, year_max=p.year_max,
        )
