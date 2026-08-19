from __future__ import annotations

from typing import Callable


PressureFunction = Callable[[float], float]


def make_triangular_earth_pressure_function(
    *,
    wall_height: float,
    coefficient: float,
    unit_weight: float,
) -> PressureFunction:
    """
    Create an active-earth-pressure function.

    Parameters
    ----------
    wall_height:
        Wall height in metres.

    coefficient:
        Active earth pressure coefficient Ka.

    unit_weight:
        Soil unit weight in kN/m3.

    Returns
    -------
    PressureFunction
        Function accepting elevation z in metres from
        the wall base and returning lateral pressure
        in kN/m2.

    Pressure distribution:

        p(z) = Ka * gamma * (H - z)

    Therefore:

        p(base) = Ka * gamma * H
        p(top)  = 0
    """

    if wall_height <= 0:
        raise ValueError(
            "Wall height must be positive."
        )

    if coefficient < 0:
        raise ValueError(
            "Earth pressure coefficient must be non-negative."
        )

    if unit_weight <= 0:
        raise ValueError(
            "Soil unit weight must be positive."
        )

    def pressure(elevation: float) -> float:
        if elevation < 0:
            raise ValueError(
                "Elevation must be non-negative."
            )

        if elevation > wall_height:
            raise ValueError(
                "Elevation must not exceed wall height."
            )

        return (
            coefficient
            * unit_weight
            * (wall_height - elevation)
        )

    return pressure
