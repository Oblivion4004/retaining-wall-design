from __future__ import annotations

from dataclasses import dataclass

from backend.app.calculations.supports.levels import (
    calculate_wall_levels,
)
from backend.app.calculations.supports.reactions import (
    calculate_support_reactions,
    calculate_support_reactions_variable,
)
from backend.app.calculations.supports.pressure import (
    PressureFunction,
)
from backend.app.models.wall import WallGeometry


@dataclass(frozen=True)
class SupportReaction:
    level: float
    reaction: float


@dataclass(frozen=True)
class SegmentAction:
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
    wall_height: float

    support_reactions: tuple[SupportReaction, ...]

    segments: tuple[SegmentAction, ...]

    maximum_positive_moment: float
    maximum_negative_moment: float

    positive_moment_level: float
    negative_moment_level: float


def _uses_millimetres(wall: WallGeometry) -> bool:
    """
    Detect the legacy millimetre-based support-analysis convention.

    Existing support tests use walls such as:
        height = 9000
        supports = 3000, 6000

    The general retaining-wall API uses metres:
        height = 2.5
        supports = 1.0, 1.75
    """

    if wall.height > 100.0:
        return True

    if any(
        support.level > 100.0
        for support in wall.supports
    ):
        return True

    return False


def calculate_support_analysis(
    *,
    wall: WallGeometry,
    lateral_load_per_height: float | None = None,
    pressure_function: PressureFunction | None = None,
) -> SupportAnalysisResult:
    """
    Analyse a retaining wall with zero or more horizontal supports.

    Supports and wall geometry may use either:
        - metres for the general API, or
        - millimetres for the legacy support subsystem.

    The structural reaction solver always receives:
        wall height     -> mm
        support levels  -> mm

    The pressure function always receives:
        elevation      -> m

    Pressure is:
        kN/m2

    Structural actions returned are:
        shear          -> kN/m
        moment         -> kNm/m
    """

    if (
        lateral_load_per_height is not None
        and lateral_load_per_height < 0
    ):
        raise ValueError(
            "Lateral load per height must be non-negative."
        )

    if (
        lateral_load_per_height is None
        and pressure_function is None
    ):
        raise ValueError(
            "Either lateral_load_per_height or "
            "pressure_function must be provided."
        )

    if (
        lateral_load_per_height is not None
        and pressure_function is not None
    ):
        raise ValueError(
            "Provide either lateral_load_per_height or "
            "pressure_function, not both."
        )

    level_result = calculate_wall_levels(wall)

    use_mm = _uses_millimetres(wall)

    # ---------------------------------------------------------
    # NORMALIZE GEOMETRY TO THE STRUCTURAL SOLVER CONVENTION
    # ---------------------------------------------------------

    if use_mm:
        wall_height_mm = wall.height

        support_levels_mm = tuple(
            level
            for level in level_result.support_levels
        )

    else:
        wall_height_mm = wall.height * 1000.0

        support_levels_mm = tuple(
            level * 1000.0
            for level in level_result.support_levels
        )

    # ---------------------------------------------------------
    # STRUCTURAL SOLUTION
    # ---------------------------------------------------------

    if pressure_function is not None:
        reaction_result = calculate_support_reactions_variable(
            wall_height=wall_height_mm,
            support_levels=support_levels_mm,
            pressure_function=pressure_function,
        )

    else:
        reaction_result = calculate_support_reactions(
            wall_height=wall_height_mm,
            support_levels=support_levels_mm,
            lateral_load=lateral_load_per_height,
        )

    # ---------------------------------------------------------
    # SUPPORT REACTIONS
    # ---------------------------------------------------------

    if use_mm:
        reaction_levels = tuple(
            reaction.level * 1000.0
            for reaction in reaction_result.support_reactions
        )
    else:
        reaction_levels = tuple(
            reaction.level
            for reaction in reaction_result.support_reactions
        )

    support_reactions = tuple(
        SupportReaction(
            level=level,
            reaction=reaction.reaction,
        )
        for level, reaction in zip(
            reaction_levels,
            reaction_result.support_reactions,
        )
    )

    # ---------------------------------------------------------
    # SEGMENT ACTIONS
    #
    # The reaction solver returns section boundaries in metres.
    # Convert those back to the public WallGeometry convention.
    # ---------------------------------------------------------

    segments: list[SegmentAction] = []

    for level, solved_section in zip(
        level_result.levels,
        reaction_result.sections,
    ):
        if use_mm:
            bottom = solved_section.bottom * 1000.0
            top = solved_section.top * 1000.0
            height = solved_section.top * 1000.0 - (
                solved_section.bottom * 1000.0
            )
        else:
            bottom = solved_section.bottom
            top = solved_section.top
            height = solved_section.top - solved_section.bottom

        segments.append(
            SegmentAction(
                level_index=level.index,
                bottom=bottom,
                top=top,
                height=height,
                support_at_bottom=level.support_at_bottom,
                support_at_top=level.support_at_top,
                shear_at_bottom=solved_section.shear_bottom,
                shear_at_top=solved_section.shear_top,
                moment_at_bottom=solved_section.moment_bottom,
                moment_at_top=solved_section.moment_top,
            )
        )

    # ---------------------------------------------------------
    # GOVERNING MOMENTS
    # ---------------------------------------------------------

    positive_candidates: list[tuple[float, float]] = []
    negative_candidates: list[tuple[float, float]] = []

    for segment in segments:
        actions = (
            (
                segment.moment_at_bottom,
                segment.bottom,
            ),
            (
                segment.moment_at_top,
                segment.top,
            ),
        )

        for moment, level in actions:
            if moment >= 0:
                positive_candidates.append(
                    (moment, level)
                )
            else:
                negative_candidates.append(
                    (moment, level)
                )

    if positive_candidates:
        (
            maximum_positive_moment,
            positive_moment_level,
        ) = max(
            positive_candidates,
            key=lambda item: item[0],
        )
    else:
        maximum_positive_moment = 0.0
        positive_moment_level = 0.0

    if negative_candidates:
        (
            maximum_negative_moment,
            negative_moment_level,
        ) = min(
            negative_candidates,
            key=lambda item: item[0],
        )
    else:
        maximum_negative_moment = 0.0
        negative_moment_level = 0.0

    return SupportAnalysisResult(
        wall_height=level_result.wall_height,
        support_reactions=support_reactions,
        segments=tuple(segments),
        maximum_positive_moment=maximum_positive_moment,
        maximum_negative_moment=maximum_negative_moment,
        positive_moment_level=positive_moment_level,
        negative_moment_level=negative_moment_level,
    )
