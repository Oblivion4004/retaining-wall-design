from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class MaterialProperties(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    concrete_grade: str = Field(..., min_length=1)
    concrete_density: float = Field(..., gt=0)
    steel_grade: str = Field(..., min_length=1)
    cover: float = Field(..., gt=0)
    characteristic_strength: Optional[float] = None
    modulus_elasticity: Optional[float] = None
