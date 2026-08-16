#supports.py

from typing import Optional

from pydantic import BaseModel, ConfigDict, Field

from .enums import SupportRestraint, SupportType


class Support(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    elevation: float = Field(..., ge=0)
    support_type: SupportType = Field(default=SupportType.PROP)
    stiffness: Optional[float] = Field(default=None, ge=0)
    spacing: Optional[float] = Field(default=None, gt=0)
    design_capacity: Optional[float] = Field(default=None, ge=0)
    restraint_condition: SupportRestraint = Field(default=SupportRestraint.PARTIAL)
