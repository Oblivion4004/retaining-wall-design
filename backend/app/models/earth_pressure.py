from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict, Field


class EarthPressureCondition(str, Enum):
    ACTIVE = "ACTIVE"
    AT_REST = "AT_REST"
    PASSIVE = "PASSIVE"


class EarthPressureInput(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    height: float = Field(..., gt=0)
    unit_weight: float = Field(..., gt=0)
    friction_angle: float = Field(..., gt=0, lt=90)
    cohesion: float = Field(..., ge=0)

    condition: EarthPressureCondition = (
        EarthPressureCondition.ACTIVE
    )

    groundwater_elevation: float | None = Field(
        default=None,
        ge=0,
    )

    surcharge: float = Field(
        default=0.0,
        ge=0,
    )


class EarthPressurePoint(BaseModel):
    model_config = ConfigDict(extra="forbid")

    elevation: float = Field(..., ge=0)
    pressure: float = Field(..., ge=0)


class EarthPressureResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    coefficient: float = Field(..., ge=0)

    pressure_distribution: list[EarthPressurePoint] = Field(
        default_factory=list
    )

    resultant_force: float = Field(..., ge=0)

    resultant_elevation: float = Field(..., ge=0)

    moment_about_base: float = Field(..., ge=0)