"""Fixtures compartidas: DB en memoria, encoder dummy, etc."""
import os
import pytest
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker


@pytest.fixture
def memory_db():
    """SQLite en memoria para tests aislados."""
    from app.data.models import Base
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False)
    session = SessionLocal()
    yield session
    session.close()
    engine.dispose()


@pytest.fixture(scope="session", autouse=True)
def seeded_db(tmp_path_factory):
    """Crea una DB temporal seeded con embedded movies + perfiles antes de cualquier test."""
    db_dir = tmp_path_factory.mktemp("dbs")
    db_path = db_dir / "moviemood_test.db"
    os.environ["MOVIEMOOD_DB"] = str(db_path)

    from app.data.db import make_engine, make_session_factory
    from app.data.models import Base
    from app.data.seed_movielens import seed_embedded

    engine = make_engine(db_path)
    Base.metadata.create_all(engine)
    SessionLocal = make_session_factory(engine)
    session = SessionLocal()
    seed_embedded(session)
    session.close()
    yield db_path
