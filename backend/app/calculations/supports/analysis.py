from __future__ import annotations

from dataclasses import dataclass

from backend.app.calculations.supports.levels import (
    WallLevel,
    calculate_wall_levels,
)
from backend.app.models.wall import WallGeometry


@dataclass(frozen=True)
class SupportReaction:
    """
    Reaction developed at a wall support.

    Units:
        level: mm
        reaction: kN/m
    """

    level: float
    reaction: float


@dataclass(frozen=True)
class SegmentAction:
    """
    Structural actions for one vertical wall segment.

    Units:
        elevations and height: mm
        moment: kNm/m
        shear: kN/m
    """

    level_index: int

    bottom: float
    top: float
    height: float

    support_at_bottom: bool
    support_at_top: bool

    shear_at_bottom: float
    shear_at_top: float

    moment_at_bottom: float
    moment_at_top: float


@dataclass(frozen=True)
class SupportAnalysisResult:
    """
    Result of the vertical wall segmentation/support analysis.
    """

    wall_height: float

    support_reactions: tuple[SupportReaction, ...]

    segments: tuple[SegmentAction, ...]


def calculate_support_analysis(
    *,
    wall: WallGeometry,
    lateral_load_per_height: float,
) -> SupportAnalysisResult:
    """
    Analyse the vertical wall after introducing one or more supports.

    This first implementation establishes the structural analysis
    framework around the wall levels.

    It does NOT replace the existing earth-pressure calculations.

    Parameters
    ----------
    wall:
        Wall geometry including support locations.

    lateral_load_per_height:
        Uniform lateral load intensity.

        Units:
            kN/m²

    Returns
    -------
    SupportAnalysisResult
        Normalized support and segment information.

    Notes
    -----
    This function currently calculates the load distribution for
    each wall segment. Support reactions are initialized to zero.

    The actual multi-prop structural reaction solution will be added
    after the level/action framework is verified.
    """

    if lateral_load_per_height < 0:
        raise ValueError(
            "Lateral load per height must be non-negative."
        )

    level_result = calculate_wall_levels(wall)

    segments: list[SegmentAction] = []

    for level in level_result.levels:
        segment_height = level.height

        shear_bottom = (
            lateral_load_per_height
            * segment_height
        )

        shear_top = 0.0

        moment_bottom = (
            lateral_load_per_height
            * segment_height**2
            / 2.0
            / 1000.0
        )

        moment_top = 0.0

        segments.append(
            SegmentAction(
                level_index=level.index,
                bottom=level.bottom,
                top=level.top,
                height=segment_height,
                support_at_bottom=level.support_at_bottom,
                support_at_top=level.support_at_top,
                shear_at_bottom=shear_bottom,
                shear_at_top=shear_top,
                moment_at_bottom=moment_bottom,
                moment_at_top=moment_top,
            )
        )

    support_reactions = tuple(
        SupportReaction(
            level=level,
            reaction=0.0,
        )
        for level in level_result.support_levels
    )

    return SupportAnalysisResult(
        wall_height=level_result.wall_height,
        support_reactions=support_reactions,
        segments=tuple(segments),
    )