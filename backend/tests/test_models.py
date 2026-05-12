from app.data.models import Movie, Profile, FeedbackEvent, Base

def test_movie_has_required_fields(memory_db):
    m = Movie(
        id="m1", title="Inception",
        genres=["Sci-Fi", "Action"], language="en", year=2010,
        synopsis="Ladrón entra en sueños.",
        embedding=None,
    )
    memory_db.add(m)
    memory_db.commit()
    fetched = memory_db.query(Movie).filter_by(id="m1").one()
    assert fetched.title == "Inception"
    assert fetched.year == 2010
    assert fetched.genres == ["Sci-Fi", "Action"]

def test_profile_has_required_fields(memory_db):
    p = Profile(
        id="scifi-fan",
        name="Fan de Sci-Fi",
        description="Le gustan películas con ciencia ficción dura.",
        favorite_genres=["Sci-Fi"],
        language="en",
        year_min=2000, year_max=2025,
    )
    memory_db.add(p)
    memory_db.commit()
    assert memory_db.query(Profile).count() == 1

def test_feedback_event_links_profile_and_movie(memory_db):
    p = Profile(id="u1", name="U", description="d",
                favorite_genres=["Drama"], language="en", year_min=2000, year_max=2025)
    m = Movie(id="m1", title="T", genres=["Drama"], language="en", year=2020, synopsis="s", embedding=None)
    memory_db.add_all([p, m])
    memory_db.commit()
    f = FeedbackEvent(profile_id="u1", movie_id="m1", rating=5)
    memory_db.add(f)
    memory_db.commit()
    assert memory_db.query(FeedbackEvent).count() == 1
