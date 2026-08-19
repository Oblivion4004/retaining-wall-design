from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StabilityResult:
    vertical_force: float

    vertical_moment: float

    lateral_force: float

    lateral_moment: float

    resultant_moment: float

    eccentricity: float

    bearing_pressure: float

    base_friction: float

    sliding_factor_of_safety: float

    bearing_ok: bool

    sliding_ok: bool