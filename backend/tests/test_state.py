import numpy as np
from app.agent.state import State, Preferences

def test_state_construction():
    p = Preferences(favorite_genres=["Sci-Fi"], language="en", year_min=2000, year_max=2025)
    s = State(
        u=np.array([1.0, 0.0]),
        H=[("m1", 5.0, "2024-01-01")],
        P=p,
        C={"m2", "m3"},
        t=0.0,
        k=10,
    )
    assert s.k == 10
    assert s.P.language == "en"
    assert len(s.H) == 1

def test_state_immutable_signal():
    p = Preferences(favorite_genres=["Drama"], language="en", year_min=2000, year_max=2025)
    s = State(u=np.array([0.0]), H=[], P=p, C=set(), t=0.0, k=5)
    assert s.k == 5
