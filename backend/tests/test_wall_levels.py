import pytest

from backend.app.calculations.supports.levels import (
    calculate_wall_levels,
)
from backend.app.models.wall import WallGeometry


def make_wall(
    *,
    height=9000.0,
    supports=None,
):
    return WallGeometry(
        height=height,
        top_thickness=225.0,
        base_thickness=350.0,
        toe_length=1675.0,
        heel_length=1675.0,
        base_width=3500.0,
        foundation_depth=0.0,
        supports=supports or [],
    )


def test_wall_without_supports_is_one_level():
    result = calculate_wall_levels(
        make_wall()
    )

    assert result.support_levels == ()

    assert len(result.levels) == 1

    level = result.levels[0]

    assert level.bottom == pytest.approx(0.0)
    assert level.top == pytest.approx(9000.0)
    assert level.height == pytest.approx(9000.0)

    assert not level.support_at_top
    assert not level.support_at_bottom


def test_wall_with_two_props_creates_three_levels():
    result = calculate_wall_levels(
        make_wall(
            supports=[
                {"level": 3000},
                {"level": 6000},
            ]
        )
    )

    assert result.support_levels == (
        3000.0,
        6000.0,
    )

    assert len(result.levels) == 3

    assert result.levels[0].bottom == 0.0
    assert result.levels[0].top == 3000.0
    assert result.levels[0].height == 3000.0

    assert result.levels[1].bottom == 3000.0
    assert result.levels[1].top == 6000.0
    assert result.levels[1].height == 3000.0

    assert result.levels[2].bottom == 6000.0
    assert result.levels[2].top == 9000.0
    assert result.levels[2].height == 3000.0


def test_supports_are_sorted():
    result = calculate_wall_levels(
        make_wall(
            supports=[
                {"level": 6000},
                {"level": 3000},
            ]
        )
    )

    assert result.support_levels == (
        3000.0,
        6000.0,
    )


def test_duplicate_support_levels_are_removed():
    result = calculate_wall_levels(
        make_wall(
            supports=[
                {"level": 3000},
                {"level": 3000},
                {"level": 6000},
            ]
        )
    )

    assert result.support_levels == (
        3000.0,
        6000.0,
    )

    assert len(result.levels) == 3


def test_support_at_or_above_wall_height_is_rejected():
    with pytest.raises(ValueError):
        calculate_wall_levels(
            make_wall(
                supports=[
                    {"level": 9000},
                ]
            )
        )


def test_support_above_wall_height_is_rejected():
    with pytest.raises(ValueError):
        calculate_wall_levels(
            make_wall(
                supports=[
                    {"level": 10000},
                ]
            )
        )
