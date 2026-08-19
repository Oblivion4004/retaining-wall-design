from __future__ import annotations

from math import radians, sin, tan

from backend.app.calculations.earth_pressure import (
    active_earth_pressure_coefficient,
)
from backend.app.calculations.supports.pressure import (
    PressureFunction,
)


def make_legacy_wall_pressure_function(
    *,
    wall_height: float,
    friction_angle: float,
    soil_unit_weight: float,
    submerged_unit_weight: float,
    cohesion: float,
    groundwater_elevation: float | None = None,
    surcharge_dead: float = 0.0,
    surcharge_live: float = 0.0,
    line_load_dead: float = 0.0,
    line_load_live: float = 0.0,
    line_load_distance: float = 0.0,
) -> PressureFunction:
    """
    Create a continuous lateral pressure function based on
    the existing RCC61 legacy earth-pressure conventions.

    Elevation z is measured upward from the wall base.

    Returned pressure:
        kN/m2

    This function is intended for the multi-support structural
    analysis. It does NOT replace the existing legacy load
    component calculations.
    """

    if wall_height <= 0:
        raise ValueError(
            "Wall height must be positive."
        )

    if soil_unit_weight <= 0:
        raise ValueError(
            "Soil unit weight must be positive."
        )

    if submerged_unit_weight <= 0:
        raise ValueError(
            "Submerged unit weight must be positive."
        )

    if groundwater_elevation is None:
        groundwater_elevation = 0.0

    if groundwater_elevation < 0:
        raise ValueError(
            "Groundwater elevation must be non-negative."
        )

    if groundwater_elevation > wall_height:
        raise ValueError(
            "Groundwater elevation must not exceed wall height."
        )

    if line_load_distance < 0:
        raise ValueError(
            "Line load distance must be non-negative."
        )

    ka = active_earth_pressure_coefficient(
        friction_angle
    )

    kac = 2.0 * sin(
        radians(45.0)
    ) * (ka ** 0.5)

    def pressure(elevation: float) -> float:
        if elevation < 0:
            raise ValueError(
                "Elevation must be non-negative."
            )

        if elevation > wall_height:
            raise ValueError(
                "Elevation must not exceed wall height."
            )

        z = elevation

        # -----------------------------------------------------
        # DEPTH BELOW GROUND SURFACE
        # -----------------------------------------------------

        depth = wall_height - z

        # -----------------------------------------------------
        # BASIC EARTH PRESSURE
        #
        # Legacy basis:
        #
        # p = Ka * gamma * depth
        #     - cohesion contribution
        #
        # Keep pressure non-negative.
        # -----------------------------------------------------

        if z >= groundwater_elevation:
            earth_pressure = (
                ka
                * soil_unit_weight
                * depth
                - cohesion * kac
            )
        else:
            saturated_depth = (
                groundwater_elevation - z
            )

            dry_depth = (
                wall_height
                - groundwater_elevation
            )

            earth_pressure = (
                ka
                * (
                    soil_unit_weight
                    * dry_depth
                    +
                    submerged_unit_weight
                    * saturated_depth
                )
                - cohesion * kac
            )

        # -----------------------------------------------------
        # SURCHARGE PRESSURE
        # -----------------------------------------------------

        surcharge_pressure = (
            ka
            * (
                surcharge_dead
                + surcharge_live
            )
        )

        # -----------------------------------------------------
        # LINE LOAD PRESSURE
        #
        # Legacy workbook models the line load as:
        #
        # PL = LQK * Ka
        #
        # concentrated at an elevation determined from X.
        #
        # For the continuous support-analysis model, distribute
        # its influence over the effective zone rather than
        # creating a singular pressure spike.
        # -----------------------------------------------------

        line_height = (
            wall_height
            - line_load_distance
            * tan(radians(40.0))
        )

        if line_height <= 0:
            line_pressure = 0.0
        elif z <= line_height:
            line_pressure = (
                ka
                * (
                    line_load_dead
                    + line_load_live
                )
                / line_height
            )
        else:
            line_pressure = 0.0

        total_pressure = (
            max(earth_pressure, 0.0)
            + surcharge_pressure
            + line_pressure
        )

        # -----------------------------------------------------
        # WATER PRESSURE
        # -----------------------------------------------------

        if z < groundwater_elevation:
            water_pressure = (
                10.0
                * (
                    groundwater_elevation
                    - z
                )
            )
        else:
            water_pressure = 0.0

        return (
            total_pressure
            + water_pressure
        )

    return pressure