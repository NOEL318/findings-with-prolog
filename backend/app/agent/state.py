"""State del agente — la representación numérica del usuario en cada request."""
from __future__ import annotations
from dataclasses import dataclass, field
import numpy as np


@dataclass
class Preferences:
    favorite_genres: list[str]
    language: str
    year_min: int
    year_max: int


@dataclass
class State:
    """S = (u, H, P, C, t, k) — ver PDF Actividad 2."""
    u: np.ndarray
    H: list[tuple[str, float, str]]
    P: Preferences
    C: set[str]
    t: float
    k: int
