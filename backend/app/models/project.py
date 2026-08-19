from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .enums import UnitSystem
from .loads import LoadCase
from .materials import MaterialProperties
from .results import CalculationResults
from .soil import SoilProperties
from .supports import Support
from .wall import WallGeometry
from .code_config import DesignCodeConfiguration


class Project(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(..., min_length=1)
    description: Optional[str] = None
    unit_system: UnitSystem = Field(default=UnitSystem.SI)
    wall: WallGeometry
    soil: SoilProperties
    materials: MaterialProperties
    supports: List[Support] = Field(default_factory=list)
    loads: List[LoadCase] = Field(default_factory=list)
    groundwater: Optional[float] = None
    design_code: Optional[str] = None
    code_configuration: Optional[DesignCodeConfiguration] = None
    results: Optional[CalculationResults] = None

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Project name must not be empty")
        return value.strip()

    @model_validator(mode="after")
    def validate_structure(self) -> "Project":
        if not self.wall:
            raise ValueError("A wall definition is required")
        if not self.soil:
            raise ValueError("Soil properties are required")
        if not self.materials:
            raise ValueError("Material properties are required")

        if self.supports:
            elevations = [support.elevation for support in self.supports]
            if len(elevations) != len(set(elevations)):
                raise ValueError("Duplicate support elevations are not allowed")
            if any(support.elevation < 0 for support in self.supports):
                raise ValueError("Support elevations must be non-negative")
            if any(support.elevation > self.wall.height for support in self.supports):
                raise ValueError("Support elevations must be within the wall height")
            self.supports = sorted(self.supports, key=lambda support: support.elevation)

        if self.groundwater is not None:
            if self.groundwater < 0 or self.groundwater > self.wall.height:
                raise ValueError("Groundwater elevation must be between the base datum and the wall top")

        for load in self.loads:
            if load.start_elevation is not None and load.start_elevation < 0:
                raise ValueError("Load start elevation must be non-negative")
            if load.end_elevation is not None and load.end_elevation < 0:
                raise ValueError("Load end elevation must be non-negative")
            if load.start_elevation is not None and load.end_elevation is not None:
                if load.start_elevation > load.end_elevation:
                    raise ValueError("Load start elevation cannot exceed load end elevation")
            for elevation in (load.start_elevation, load.end_elevation):
                if elevation is not None and elevation > self.wall.height:
                    raise ValueError("Load elevations must be within the wall height")

        return self
