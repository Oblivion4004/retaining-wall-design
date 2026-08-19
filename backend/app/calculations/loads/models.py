from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class LateralLoad(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    magnitude: float = Field(..., ge=0)
    application_elevation: float = Field(..., ge=0)
    direction: str = "lateral"


class LoadCombination(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    factors: dict[str, float] = Field(default_factory=dict)


class LoadResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    loads: list[LateralLoad] = Field(default_factory=list)
    combinations: list[LoadCombination] = Field(default_factory=list)