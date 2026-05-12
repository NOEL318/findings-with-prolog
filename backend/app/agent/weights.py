"""Pesos w1..w4 de la función f(s,m). Inmutables; normalización vía .normalized()."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class Weights:
    w1: float
    w2: float
    w3: float
    w4: float

    def normalized(self) -> "Weights":
        clamped = [max(0.0, v) for v in (self.w1, self.w2, self.w3, self.w4)]
        total = sum(clamped)
        if total == 0:
            return DEFAULT_WEIGHTS
        return Weights(*(v / total for v in clamped))


DEFAULT_WEIGHTS = Weights(w1=0.60, w2=0.20, w3=0.15, w4=0.05)
