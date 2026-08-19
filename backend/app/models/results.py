from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from .enums import CheckStatus


class CalculationCheck(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(..., min_length=1)
    value: Optional[float] = None
    limit: Optional[float] = None
    unit: Optional[str] = None
    status: CheckStatus = CheckStatus.NOT_CHECKED
    message: Optional[str] = None
    governing: bool = False
    details: Optional[str] = None


class CalculationWarning(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    code: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)


class CalculationError(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    code: str = Field(..., min_length=1)
    message: str = Field(..., min_length=1)


class CalculationResults(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    geometry: List[CalculationCheck] = Field(default_factory=list)
    earth_pressure: List[CalculationCheck] = Field(default_factory=list)
    loads: List[CalculationCheck] = Field(default_factory=list)
    weights: List[CalculationCheck] = Field(default_factory=list)
    stability: List[CalculationCheck] = Field(default_factory=list)
    support_reactions: List[CalculationCheck] = Field(default_factory=list)
    wall_actions: List[CalculationCheck] = Field(default_factory=list)
    slenderness: List[CalculationCheck] = Field(default_factory=list)
    stem_design: List[CalculationCheck] = Field(default_factory=list)
    heel_design: List[CalculationCheck] = Field(default_factory=list)
    toe_design: List[CalculationCheck] = Field(default_factory=list)
    shear_key_design: List[CalculationCheck] = Field(default_factory=list)
    crack_width: List[CalculationCheck] = Field(default_factory=list)
    warnings: List[CalculationWarning] = Field(default_factory=list)
    errors: List[CalculationError] = Field(default_factory=list)
    overall_status: CheckStatus = CheckStatus.NOT_CHECKED
