from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


CalculationStatus = Literal[
    "PASS",
    "FAIL",
    "WARNING",
    "NOT_CHECKED",
]


class CalculationWarning(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str
    message: str
    severity: Literal["INFO", "WARNING", "ERROR"]


class CalculationResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    calculation_name: str
    status: CalculationStatus = "NOT_CHECKED"

    demand: float | None = None
    capacity: float | None = None
    utilization: float | None = Field(default=None, ge=0)

    value: float | None = None
    unit: str | None = None

    warnings: list[CalculationWarning] = Field(default_factory=list)

    details: dict[str, Any] = Field(default_factory=dict)