from __future__ import annotations

from dataclasses import dataclass

from backend.app.calculations.supports.levels import (
    calculate_wall_levels,
)
from backend.app.models.wall import WallGeometry


LEGACY_EFFECTIVE_HEIGHT_FACTOR = 0.9
LEGACY_SLENDERNESS_LIMIT = 15.0


@dataclass(frozen=True)
class SlendernessResult:
    """Legacy-compatible slenderness check for one wall segment.

    Units:
        elevations, segment/design/effective heights  m
        wall thickness                                mm
        slenderness ratio and effective-height factor -

    ``lower_restraint`` and ``upper_restraint`` describe the adjacent
    boundaries. They are retained for a future code-specific determination of
    effective-length factors; the legacy factor is not varied by them.
    """

    segment_number: int

    lower_elevation_m: float
    upper_elevation_m: float
    segment_height_m: float
    design_span_m: float
    effective_height_m: float

    wall_thickness_mm: float
    effective_height_factor: float
    slenderness_ratio: float
    slenderness_limit: float

    lower_restraint: str
    upper_restraint: str

    slenderness_ok: bool


def _boundary_restraints(
    *,
    wall: WallGeometry,
    bottom: float,
    top: float,
) -> tuple[str, str]:
    """Return descriptive restraint labels without inferring new factors."""

    support_by_level = {
        support.level: support
        for support in wall.supports
    }

    lower_support = support_by_level.get(bottom)
    upper_support = support_by_level.get(top)

    lower_restraint = (
        "fixed_base"
        if bottom == 0.0
        else (
            lower_support.restraint
            if lower_support is not None
            else "unknown"
        )
    )
    upper_restraint = (
        "free_top"
        if top == wall.height
        else (
            upper_support.restraint
            if upper_support is not None
            else "unknown"
        )
    )

    return lower_restraint, upper_restraint


def calculate_segment_slenderness(
    *,
    wall: WallGeometry,
    wall_thickness_mm: float | None = None,
) -> tuple[SlendernessResult, ...]:
    """Calculate the legacy slenderness ratio for every wall segment.

    The legacy workbook's ``STABILITY!C14`` defines the ratio and limit:

        0.9 * (He - Tb / 2) / Tw < 15

    ``STABILITY!C16`` identifies ``He - Tb / 2`` as the design span for the
    fixed-base, propped-cantilever wall.  The current support model permits
    arbitrary internal support levels, so each segment is independently
    checked.  Only the segment at the fixed base receives the legacy ``Tb/2``
    deduction; a support-to-support or support-to-top segment has its clear
    segment height as its design span.

    The current model has no established code-specific mapping from ``prop``
    or ``fixed`` restraints to a different effective-height factor. Therefore
    the legacy factor 0.9 is retained for every segment and the restraint
    labels are exposed for later refinement.
    """

    thickness_mm = (
        wall.top_thickness * 1000.0
        if wall_thickness_mm is None
        else wall_thickness_mm
    )

    if thickness_mm <= 0:
        raise ValueError("Wall thickness must be positive.")

    level_result = calculate_wall_levels(wall)
    base_thickness_m = wall.base_thickness

    results: list[SlendernessResult] = []

    for level in level_result.levels:
        design_span_m = level.height

        if level.bottom == 0.0:
            # Legacy STABILITY!C14/C16: He - Tb / 2.
            design_span_m -= base_thickness_m / 2.0

        if design_span_m <= 0:
            raise ValueError(
                "Segment design span must be positive."
            )

        effective_height_m = (
            LEGACY_EFFECTIVE_HEIGHT_FACTOR * design_span_m
        )
        slenderness_ratio = (
            effective_height_m / (thickness_mm / 1000.0)
        )
        lower_restraint, upper_restraint = _boundary_restraints(
            wall=wall,
            bottom=level.bottom,
            top=level.top,
        )

        results.append(
            SlendernessResult(
                segment_number=level.index,
                lower_elevation_m=level.bottom,
                upper_elevation_m=level.top,
                segment_height_m=level.height,
                design_span_m=design_span_m,
                effective_height_m=effective_height_m,
                wall_thickness_mm=thickness_mm,
                effective_height_factor=(
                    LEGACY_EFFECTIVE_HEIGHT_FACTOR
                ),
                slenderness_ratio=slenderness_ratio,
                slenderness_limit=LEGACY_SLENDERNESS_LIMIT,
                lower_restraint=lower_restraint,
                upper_restraint=upper_restraint,
                slenderness_ok=(
                    slenderness_ratio < LEGACY_SLENDERNESS_LIMIT
                ),
            )
        )

    return tuple(results)
