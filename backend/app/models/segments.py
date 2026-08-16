#segments.py

from __future__ import annotations

from typing import List, Sequence

from pydantic import BaseModel, ConfigDict, Field

from .supports import Support


class WallSegment(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    segment_id: int = Field(..., ge=0)
    start_elevation: float = Field(..., ge=0)
    end_elevation: float = Field(..., ge=0)
    clear_height: float = Field(..., gt=0)
    lower_support: Support | None = None
    upper_support: Support | None = None


def generate_wall_segments(
    height: float,
    supports: Sequence[Support | dict] | None = None,
) -> List[WallSegment]:
    """Generate wall segments between the base datum and wall top.

    Segment boundaries are defined by the wall base, valid support elevations,
    and wall top.

    Supports at elevation 0.0 or at the wall height are valid boundary
    supports. Zero-length segments are never generated.

    Supports outside the wall height are rejected rather than silently ignored.
    """

    if height <= 0:
        raise ValueError("Wall height must be positive")

    normalized_supports: List[Support] = []

    if supports:
        for support in supports:
            support_model = (
                Support(**support)
                if isinstance(support, dict)
                else support
            )
            normalized_supports.append(support_model)

    # Reject supports outside the wall geometry.
    for support in normalized_supports:
        if support.elevation > height:
            raise ValueError(
                f"Support elevation {support.elevation} exceeds "
                f"wall height {height}"
            )

    # Reject duplicate elevations.
    elevations_seen: set[float] = set()

    for support in normalized_supports:
        if support.elevation in elevations_seen:
            raise ValueError(
                f"Duplicate support elevation: {support.elevation}"
            )
        elevations_seen.add(support.elevation)

    # Canonical deterministic ordering.
    ordered_supports = sorted(
        normalized_supports,
        key=lambda support: support.elevation,
    )

    support_lookup = {
        support.elevation: support
        for support in ordered_supports
    }

    # Internal supports become segment boundaries.
    internal_elevations = [
        support.elevation
        for support in ordered_supports
        if 0.0 < support.elevation < height
    ]

    boundaries = [0.0, *internal_elevations, height]

    segments: List[WallSegment] = []

    for index, (start, end) in enumerate(
        zip(boundaries[:-1], boundaries[1:])
    ):
        if end <= start:
            continue

        lower_support = support_lookup.get(start)
        upper_support = support_lookup.get(end)

        segments.append(
            WallSegment(
                segment_id=index,
                start_elevation=start,
                end_elevation=end,
                clear_height=end - start,
                lower_support=lower_support,
                upper_support=upper_support,
            )
        )

    return segments