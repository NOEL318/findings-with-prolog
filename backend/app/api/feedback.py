"""a5: solicitar_feedback — persiste evento de rating del usuario."""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.config import settings
from app.data.db import make_engine, make_session_factory
from app.data.models import Profile, Movie, FeedbackEvent

router = APIRouter(tags=["feedback"])

_engine = None
_Session = None


def _get_session():
    global _engine, _Session
    if _engine is None:
        _engine = make_engine(settings.db_path)
        _Session = make_session_factory(_engine)
    return _Session()


class FeedbackIn(BaseModel):
    user_id: str
    movie_id: str
    rating: float = Field(ge=1.0, le=5.0)


@router.post("/feedback")
def feedback(body: FeedbackIn):
    with _get_session() as s:
        if s.query(Profile).filter_by(id=body.user_id).one_or_none() is None:
            raise HTTPException(404, f"Profile '{body.user_id}' not found")
        if s.query(Movie).filter_by(id=body.movie_id).one_or_none() is None:
            raise HTTPException(400, f"Movie '{body.movie_id}' not in catalog")
        s.add(FeedbackEvent(
            profile_id=body.user_id,
            movie_id=body.movie_id,
            rating=body.rating,
        ))
        s.commit()
    return {"created": True}
