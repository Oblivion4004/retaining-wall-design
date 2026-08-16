from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class WallSupport(BaseModel):
    """
    A horizontal support/prop acting on the retaining wall.

    The level is measured vertically from the base of the wall.

    Example:
        level=3000 means the prop/support is 3000 mm
        above the wall base.
    """

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    level: float = Field(
        ...,
        gt=0,
        description="Support elevation above wall base in mm.",
    )

    restraint: Literal[
        "prop",
        "fixed",
    ] = Field(
        default="prop",
        description="Type of horizontal restraint.",
    )

    stiffness: float | None = Field(
        default=None,
        gt=0,
        description="Optional horizontal support stiffness.",
    )