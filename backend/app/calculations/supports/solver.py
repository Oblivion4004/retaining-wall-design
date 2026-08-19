from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class SupportPoint:
    level: float


@dataclass(frozen=True)
class SolverSegment:
    index: int
    bottom: float
    top: float
    height: float

    shear_bottom: float
    shear_top: float

    moment_bottom: float
    moment_top: float


@dataclass(frozen=True)
class SupportSolverResult:
    wall_height: float

    support_levels: tuple[float, ...]

    support_reactions: tuple[float, ...]

    segments: tuple[SolverSegment, ...]

    maximum_positive_moment: float
    maximum_negative_moment: float

    positive_moment_level: float
    negative_moment_level: float


def _validate_inputs(
    *,
    wall_height: float,
    support_levels: tuple[float, ...],
    lateral_load: float,
) -> None:
    if wall_height <= 0:
        raise ValueError(
            "Wall height must be positive."
        )

    if lateral_load < 0:
        raise ValueError(
            "Lateral load must be non-negative."
        )

    previous = -1.0

    for level in support_levels:
        if level <= 0:
            raise ValueError(
                "Support level must be above the wall base."
            )

        if level >= wall_height:
            raise ValueError(
                "Support level must be below the wall top."
            )

        if level <= previous:
            raise ValueError(
                "Support levels must be strictly increasing."
            )

        previous = level


def _segment_load(
    *,
    bottom: float,
    top: float,
    lateral_load: float,
) -> float:
    """
    Resultant lateral load on one wall segment.

    Uniform lateral pressure:

        W = q * h

    Units:
        q = kN/m²
        h = m
        W = kN/m
    """

    height_m = (top - bottom) / 1000.0

    return lateral_load * height_m


def _segment_moment_about_bottom(
    *,
    bottom: float,
    top: float,
    lateral_load: float,
) -> float:
    """
    Moment of a uniform lateral pressure over one segment
    about the bottom of that segment.

        M = q * h² / 2

    Units:
        kNm/m
    """

    height_m = (top - bottom) / 1000.0

    return (
        lateral_load
        * height_m**2
        / 2.0
    )


def calculate_support_solver(
    *,
    wall_height: float,
    support_levels: tuple[float, ...] = (),
    lateral_load: float,
) -> SupportSolverResult:
    """
    Multi-level retaining-wall support solver.

    This is the structural-analysis layer for walls having
    zero or more horizontal props/supports.

    The current implementation establishes the segment load
    and equilibrium framework.

    It intentionally does not yet modify the existing stem,
    footing, earth-pressure, or stability calculations.
    """

    support_levels = tuple(
        sorted(set(support_levels))
    )

    _validate_inputs(
        wall_height=wall_height,
        support_levels=support_levels,
        lateral_load=lateral_load,
    )

    levels = (
        0.0,
        *support_levels,
        wall_height,
    )

    segments: list[SolverSegment] = []

    for index in range(len(levels) - 1):
        bottom = levels[index]
        top = levels[index + 1]

        height = top - bottom

        load = _segment_load(
            bottom=bottom,
            top=top,
            lateral_load=lateral_load,
        )

        moment = _segment_moment_about_bottom(
            bottom=bottom,
            top=top,
            lateral_load=lateral_load,
        )

        segments.append(
            SolverSegment(
                index=index + 1,
                bottom=bottom,
                top=top,
                height=height,
                shear_bottom=load,
                shear_top=0.0,
                moment_bottom=moment,
                moment_top=0.0,
            )
        )

    total_load = sum(
        segment.shear_bottom
        for segment in segments
    )

    support_reactions = tuple(
        0.0
        for _ in support_levels
    )

    if segments:
        maximum_positive_moment = max(
            segment.moment_bottom
            for segment in segments
        )

        positive_segment = max(
            segments,
            key=lambda segment: segment.moment_bottom,
        )

        positive_moment_level = (
            positive_segment.bottom
        )

    else:
        maximum_positive_moment = 0.0
        positive_moment_level = 0.0

    maximum_negative_moment = 0.0
    negative_moment_level = 0.0

    return SupportSolverResult(
        wall_height=wall_height,
        support_levels=support_levels,
        support_reactions=support_reactions,
        segments=tuple(segments),
        maximum_positive_moment=maximum_positive_moment,
        maximum_negative_moment=maximum_negative_moment,
        positive_moment_level=positive_moment_level,
        negative_moment_level=negative_moment_level,
    )