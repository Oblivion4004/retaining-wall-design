# loads.py

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field, model_validator

from .enums import LoadCategory


class LoadCase(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    name: str = Field(..., min_length=1)
    category: LoadCategory = Field(
        default=LoadCategory.DEAD
    )
    magnitude: float = Field(
        ...,
        ge=0,
    )

    # Vertical/elevation range for distributed loads.
    start_elevation: Optional[float] = Field(
        default=None,
        ge=0,
    )

    end_elevation: Optional[float] = Field(
        default=None,
        ge=0,
    )

    # Horizontal distance from the wall reference used
    # by the legacy line-load equations.
    #
    # Units: metres.
    #
    # This is intentionally separate from elevation because
    # the legacy RCC61 workbook uses X independently of
    # vertical load position.
    line_load_distance: Optional[float] = Field(
        default=None,
        ge=0,
    )

    @model_validator(mode="after")
    def validate_elevation_range(self) -> "LoadCase":
        if (
            self.start_elevation is not None
            and self.end_elevation is not None
            and self.start_elevation > self.end_elevation
        ):
            raise ValueError(
                "Load start elevation cannot exceed load end elevation"
            )

        return self