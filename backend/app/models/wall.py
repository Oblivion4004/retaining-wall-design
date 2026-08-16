#wall.py    
from pydantic import BaseModel, ConfigDict, Field

from .enums import WallType

from .support import WallSupport


class WallGeometry(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    height: float = Field(..., gt=0)
    top_thickness: float = Field(..., gt=0)
    base_thickness: float = Field(..., gt=0)
    toe_length: float = Field(..., ge=0)
    heel_length: float = Field(..., ge=0)
    base_width: float = Field(..., gt=0)
    foundation_depth: float = Field(..., ge=0)
    wall_type: WallType = Field(default=WallType.CANTILEVER)

    supports: list[WallSupport] = Field(
        default_factory=list,
        description="Horizontal supports/props acting on the wall.",
    )
