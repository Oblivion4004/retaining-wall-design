import pytest

from backend.app.calculations.structural.slenderness import (
    calculate_segment_slenderness,
)
from backend.app.models.wall import WallGeometry
from backend.app.models.support import WallSupport


def make_multi_support_wall():
    return WallGeometry(
        height=6.0,
        top_thickness=0.225,
        base_thickness=0.35,
        toe_length=1.675,
        heel_length=1.675,
        base_width=3.5,
        foundation_depth=0.0,
        supports=[
            WallSupport(level=2.0, restraint="prop"),
            WallSupport(level=4.0, restraint="prop"),
        ],
    )


def test_multiple_supports_create_multiple_slenderness_segments():
    wall = make_multi_support_wall()

    result = calculate_segment_slenderness(wall=wall)

    assert len(result) == 3

    assert result[0].lower_elevation_m == pytest.approx(0.0)
    assert result[0].upper_elevation_m == pytest.approx(2.0)

    assert result[1].lower_elevation_m == pytest.approx(2.0)
    assert result[1].upper_elevation_m == pytest.approx(4.0)

    assert result[2].lower_elevation_m == pytest.approx(4.0)
    assert result[2].upper_elevation_m == pytest.approx(6.0)


def test_multiple_supports_use_each_segment_height():
    wall = make_multi_support_wall()

    result = calculate_segment_slenderness(wall=wall)

    assert [r.segment_height_m for r in result] == pytest.approx(
        [2.0, 2.0, 2.0]
    )

    assert [r.design_span_m for r in result] == pytest.approx(
        [1.825, 2.0, 2.0]
    )


def test_multiple_supports_are_individually_checked():
    wall = make_multi_support_wall()

    result = calculate_segment_slenderness(wall=wall)

    assert all(
        r.slenderness_ratio > 0
        for r in result
    )

    assert all(
        r.slenderness_limit == pytest.approx(15.0)
        for r in result
    )

    assert result[0].lower_restraint == "fixed_base"
    assert result[0].upper_restraint == "prop"

    assert result[1].lower_restraint == "prop"
    assert result[1].upper_restraint == "prop"

    assert result[2].lower_restraint == "prop"
    assert result[2].upper_restraint == "free_top"