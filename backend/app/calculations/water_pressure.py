from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


WATER_UNIT_WEIGHT = 10.0  # kN/m³


class WaterPressureResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    water_depth: float = Field(..., ge=0)
    resultant_force: float = Field(..., ge=0)
    resultant_elevation: float = Field(..., ge=0)
    moment_about_base: float = Field(..., ge=0)


def calculate_water_pressure(
    *,
    wall_height: float,
    groundwater_elevation: float | None,
) -> WaterPressureResult:
    """
    Calculate the hydrostatic lateral water force.

    The legacy workbook uses:

        PW = 10 * Hw² / 2

    and locates the resultant at:

        Hw / 3

    above the base.

    Elevations are measured from the wall/base datum.
    """

    if wall_height <= 0:
        raise ValueError("Wall height must be positive")

    if groundwater_elevation is None:
        water_depth = 0.0
    else:
        if groundwater_elevation < 0:
            raise ValueError(
                "Groundwater elevation must be non-negative"
            )

        if groundwater_elevation > wall_height:
            raise ValueError(
                "Groundwater elevation must not exceed wall height"
            )

        water_depth = groundwater_elevation

    resultant_force = (
        WATER_UNIT_WEIGHT * water_depth**2 / 2.0
    )

    resultant_elevation = (
        water_depth / 3.0
        if water_depth > 0
        else 0.0
    )

    moment_about_base = (
        resultant_force * resultant_elevation
    )

    return WaterPressureResult(
        water_depth=water_depth,
        resultant_force=resultant_force,
        resultant_elevation=resultant_elevation,
        moment_about_base=moment_about_base,
    )