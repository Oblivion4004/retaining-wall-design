from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .enums import SoilCategory


class SoilProperties(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    unit_weight: float = Field(..., gt=0)
    friction_angle: float = Field(..., gt=0, lt=90)
    cohesion: float = Field(..., ge=0)
    allowable_bearing_pressure: float = Field(..., gt=0)
    soil_category: SoilCategory = Field(default=SoilCategory.BACKFILL)
    saturation_unit_weight: Optional[float] = None

    @field_validator("saturation_unit_weight")
    @classmethod
    def validate_saturation_unit_weight(cls, value: Optional[float]) -> Optional[float]:
        if value is not None and value <= 0:
            raise ValueError("Saturation unit weight must be positive when provided")
        return value
