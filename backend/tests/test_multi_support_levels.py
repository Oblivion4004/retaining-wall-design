import pytest

from backend.app.calculations.supports.levels import (
    calculate_wall_levels,
)
from backend.app.models.wall import WallGeometry
from backend.app.models.support import WallSupport


def make_wall():
    return WallGeometry(
        height=6.0,
        top_thickness=0.225,
        base_thickness=0.35,
        toe_length=1.675,
        heel_length=1.675,
        base_width=3.5,
        foundation_depth=0.0,
        supports=[
            WallSupport(level=1.5, restraint="prop"),
            WallSupport(level=3.5, restraint="prop"),
            WallSupport(level=5.0, restraint="prop"),
        ],
    )


def test_three_supports_create_four_segments():
    result = calculate_wall_levels(make_wall())

    assert len(result.levels) == 4

    assert result.support_levels == (
        1.5,
        3.5,
        5.0,
    )


def test_segment_boundaries_are_correct():
    result = calculate_wall_levels(make_wall())

    boundaries = [
        (level.bottom, level.top)
        for level in result.levels
    ]

    assert boundaries == [
        (0.0, 1.5),
        (1.5, 3.5),
        (3.5, 5.0),
        (5.0, 6.0),
    ]


def test_segment_heights_are_correct():
    result = calculate_wall_levels(make_wall())

    assert [
        level.height
        for level in result.levels
    ] == pytest.approx([
        1.5,
        2.0,
        1.5,
        1.0,
    ])