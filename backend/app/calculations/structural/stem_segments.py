from __future__ import annotations

from dataclasses import dataclass

from backend.app.calculations.structural.stem import (
    StemDesignResult,
    calculate_stem_design,
)
from backend.app.calculations.supports.analysis import (
    SegmentAction,
)


@dataclass(frozen=True)
class StemSegmentDesignResult:
    """
    RCC design result for one wall segment.

    Elevations are in metres.

    Structural actions:
        moment -> kNm/m
        shear  -> kN/m

    Reinforcement:
        mm2/m
    """

    segment_number: int

    bottom_elevation: float
    top_elevation: float
    height: float

    external_moment: float
    internal_moment: float

    governing_shear: float
    shear_elevation: float

    design: StemDesignResult


def _face_moments(
    segment: SegmentAction,
) -> tuple[float, float]:
    """
    Extract the governing external and internal bending
    moments from one segment.

    Sign convention:

        Negative moment -> external face
        Positive moment -> internal face
    """

    moments = (
        segment.moment_at_bottom,
        segment.moment_at_top,
    )

    negative_moments = [
        abs(moment)
        for moment in moments
        if moment < 0.0
    ]

    positive_moments = [
        abs(moment)
        for moment in moments
        if moment > 0.0
    ]

    external_moment = (
        max(negative_moments)
        if negative_moments
        else 0.0
    )

    internal_moment = (
        max(positive_moments)
        if positive_moments
        else 0.0
    )

    return external_moment, internal_moment


def _governing_shear(
    segment: SegmentAction,
) -> tuple[float, float]:
    """
    Return:

        governing shear
        elevation at which it occurs
    """

    bottom_shear = abs(
        segment.shear_at_bottom
    )

    top_shear = abs(
        segment.shear_at_top
    )

    if bottom_shear >= top_shear:
        return (
            bottom_shear,
            segment.bottom,
        )

    return (
        top_shear,
        segment.top,
    )


def calculate_stem_segment_design(
    *,
    segment: SegmentAction,
    wall_thickness_mm: float,
    cover_mm: float,
    concrete_grade: float,
    concrete_gamma: float,
    steel_grade: float,
    steel_gamma: float,
    external_bar_diameter_mm: float,
    external_spacing_mm: float,
    internal_bar_diameter_mm: float,
    internal_spacing_mm: float,
) -> StemSegmentDesignResult:
    """
    Design one retaining-wall stem segment.

    The structural analysis supplies the segment actions.
    The existing legacy-tested stem design routine performs
    the RCC calculations.
    """

    external_moment, internal_moment = _face_moments(
        segment
    )

    governing_shear, shear_elevation = _governing_shear(
        segment
    )

    design = calculate_stem_design(
        wall_thickness=wall_thickness_mm,
        cover=cover_mm,
        concrete_grade=concrete_grade,
        concrete_gamma=concrete_gamma,
        steel_grade=steel_grade,
        steel_gamma=steel_gamma,
        external_moment=external_moment,
        internal_moment=internal_moment,
        external_shear=governing_shear,
        internal_shear=governing_shear,
        external_bar_diameter=external_bar_diameter_mm,
        external_spacing=external_spacing_mm,
        internal_bar_diameter=internal_bar_diameter_mm,
        internal_spacing=internal_spacing_mm,
    )

    return StemSegmentDesignResult(
        segment_number=segment.level_index,
        bottom_elevation=segment.bottom,
        top_elevation=segment.top,
        height=segment.height,
        external_moment=external_moment,
        internal_moment=internal_moment,
        governing_shear=governing_shear,
        shear_elevation=shear_elevation,
        design=design,
    )