from __future__ import annotations

from dataclasses import dataclass

from backend.app.models.wall import WallGeometry


@dataclass(frozen=True)
class WallLevel:
    """
    One vertical segment of the retaining wall.

    Elevations are measured from the bottom/base of the wall.

    Units:
        metres
    """

    index: int
    bottom: float
    top: float
    height: float

    support_at_top: bool
    support_at_bottom: bool


@dataclass(frozen=True)
class WallLevelResult:
    """
    Normalized vertical wall segmentation.

    Units:
        metres
    """

    wall_height: float
    levels: tuple[WallLevel, ...]
    support_levels: tuple[float, ...]


def calculate_wall_levels(
    wall: WallGeometry,
) -> WallLevelResult:
    """
    Convert wall geometry and support elevations into
    vertical wall segments.

    WallGeometry and WallSupport use metres.

    Supports are measured vertically from the wall base.
    """

    wall_height = wall.height

    if wall_height <= 0:
        raise ValueError(
            "Wall height must be positive."
        )

    support_levels = sorted(
        {
            support.level
            for support in wall.supports
        }
    )

    for level in support_levels:
        if level <= 0:
            raise ValueError(
                f"Support level {level:g} m must be above the wall base."
            )

        if level >= wall_height:
            raise ValueError(
                f"Support level {level:g} m must be below "
                f"wall height {wall_height:g} m."
            )

    levels = [
        0.0,
        *support_levels,
        wall_height,
    ]

    wall_levels: list[WallLevel] = []

    for index in range(len(levels) - 1):
        bottom = levels[index]
        top = levels[index + 1]

        segment_height = top - bottom

        if segment_height <= 0:
            raise ValueError(
                "Wall levels must be strictly increasing."
            )

        wall_levels.append(
            WallLevel(
                index=index + 1,
                bottom=bottom,
                top=top,
                height=segment_height,
                support_at_top=top in support_levels,
                support_at_bottom=bottom in support_levels,
            )
        )

    return WallLevelResult(
        wall_height=wall_height,
        levels=tuple(wall_levels),
        support_levels=tuple(support_levels),
    )