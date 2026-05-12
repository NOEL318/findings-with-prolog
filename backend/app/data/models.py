"""SQLAlchemy models para catálogo, perfiles y feedback."""
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, JSON, ForeignKey, DateTime
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Movie(Base):
    __tablename__ = "movies"

    id = Column(String, primary_key=True)
    title = Column(String, nullable=False)
    genres = Column(JSON, nullable=False)
    language = Column(String, nullable=False)
    year = Column(Integer, nullable=False)
    synopsis = Column(String, nullable=False)
    embedding = Column(JSON, nullable=True)

    feedbacks = relationship("FeedbackEvent", back_populates="movie")


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String, nullable=False)
    favorite_genres = Column(JSON, nullable=False)
    language = Column(String, nullable=False)
    year_min = Column(Integer, nullable=False)
    year_max = Column(Integer, nullable=False)

    feedbacks = relationship("FeedbackEvent", back_populates="profile")


class FeedbackEvent(Base):
    __tablename__ = "feedback_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(String, ForeignKey("profiles.id"), nullable=False)
    movie_id = Column(String, ForeignKey("movies.id"), nullable=False)
    rating = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)

    profile = relationship("Profile", back_populates="feedbacks")
    movie = relationship("Movie", back_populates="feedbacks")
