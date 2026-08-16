import pytest

from backend.app.calculations.supports.analysis import (
    calculate_support_analysis,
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


def test_single_wall_without_supports():
    result = calculate_support_analysis(
        wall=make_wall(),
        lateral_load_per_height=20.0,
    )

    assert result.wall_height == pytest.approx(9000.0)

    assert result.support_reactions == ()

    assert len(result.segments) == 1

    segment = result.segments[0]

    assert segment.bottom == pytest.approx(0.0)
    assert segment.top == pytest.approx(9000.0)
    assert segment.height == pytest.approx(9000.0)

    assert not segment.support_at_bottom
    assert not segment.support_at_top


def test_two_supports_create_three_segments():
    result = calculate_support_analysis(
        wall=make_wall(
            supports=[
                {"level": 3000},
                {"level": 6000},
            ]
        ),
        lateral_load_per_height=20.0,
    )

    assert len(result.segments) == 3

    assert result.support_reactions == (
        result.support_reactions[0],
        result.support_reactions[1],
    )

    assert len(result.support_reactions) == 2

    assert result.support_reactions[0].level == pytest.approx(
        3000.0
    )

    assert result.support_reactions[1].level == pytest.approx(
        6000.0
    )


def test_segments_have_correct_boundaries():
    result = calculate_support_analysis(
        wall=make_wall(
            supports=[
                {"level": 3000},
                {"level": 6000},
            ]
        ),
        lateral_load_per_height=20.0,
    )

    first = result.segments[0]
    second = result.segments[1]
    third = result.segments[2]

    assert first.bottom == pytest.approx(0.0)
    assert first.top == pytest.approx(3000.0)

    assert second.bottom == pytest.approx(3000.0)
    assert second.top == pytest.approx(6000.0)

    assert third.bottom == pytest.approx(6000.0)
    assert third.top == pytest.approx(9000.0)


def test_support_flags_are_correct():
    result = calculate_support_analysis(
        wall=make_wall(
            supports=[
                {"level": 3000},
                {"level": 6000},
            ]
        ),
        lateral_load_per_height=20.0,
    )

    first = result.segments[0]
    second = result.segments[1]
    third = result.segments[2]

    assert first.support_at_bottom is False
    assert first.support_at_top is True

    assert second.support_at_bottom is True
    assert second.support_at_top is True

    assert third.support_at_bottom is True
    assert third.support_at_top is False


def test_segment_load_is_based_on_segment_height():
    result = calculate_support_analysis(
        wall=make_wall(
            supports=[
                {"level": 3000},
                {"level": 6000},
            ]
        ),
        lateral_load_per_height=20.0,
    )

    for segment in result.segments:
        assert segment.shear_at_bottom == pytest.approx(
            20.0 * segment.height
        )

        assert segment.moment_at_bottom == pytest.approx(
            20.0 * segment.height**2 / 2.0 / 1000.0
        )


def test_negative_lateral_load_is_rejected():
    with pytest.raises(ValueError):
        calculate_support_analysis(
            wall=make_wall(),
            lateral_load_per_height=-20.0,
        )