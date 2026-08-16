from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from .enums import DesignCodeFamily


class DesignCodeConfiguration(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    structural_code: Optional[str] = Field(default=None, min_length=1)
    retaining_wall_code: Optional[str] = Field(default=None, min_length=1)
    foundation_code: Optional[str] = Field(default=None, min_length=1)
    seismic_code: Optional[str] = Field(default=None, min_length=1)
    code_family: Optional[DesignCodeFamily] = None
