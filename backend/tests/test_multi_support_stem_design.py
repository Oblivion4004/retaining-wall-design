import pytest

from backend.app.calculations.supports.analysis import (
    calculate_support_analysis,
)

from backend.app.calculations.structural.stem_segments import (
    calculate_stem_segment_design,
)

from backend.app.calculations.supports.pressure import (
    make_triangular_earth_pressure_function,
)
from backend.app.models.wall import WallGeometry


def make_two_prop_wall() -> WallGeometry:
    return WallGeometry(
        height=9.0,
        top_thickness=0.225,
        base_thickness=0.35,
        toe_length=1.675,
        heel_length=1.675,
        base_width=3.5,
        foundation_depth=0.0,
        supports=[
            {
                "level": 3.0,
                "restraint": "prop",
            },
            {
                "level": 6.0,
                "restraint": "prop",
            },
        ],
    )


def test_two_prop_wall_creates_three_segments():
    wall = make_two_prop_wall()

    pressure_function = make_triangular_earth_pressure_function(
        wall_height=wall.height,
        coefficient=0.5,
        unit_weight=20.0,
    )

    result = calculate_support_analysis(
        wall=wall,
        pressure_function=pressure_function,
    )

    assert len(result.segments) == 3

    assert result.segments[0].bottom == pytest.approx(0.0)
    assert result.segments[0].top == pytest.approx(3.0)

    assert result.segments[1].bottom == pytest.approx(3.0)
    assert result.segments[1].top == pytest.approx(6.0)

    assert result.segments[2].bottom == pytest.approx(6.0)
    assert result.segments[2].top == pytest.approx(9.0)


def test_two_prop_wall_has_two_support_reactions():
    wall = make_two_prop_wall()

    pressure_function = make_triangular_earth_pressure_function(
        wall_height=wall.height,
        coefficient=0.5,
        unit_weight=20.0,
    )

    result = calculate_support_analysis(
        wall=wall,
        pressure_function=pressure_function,
    )

    assert len(result.support_reactions) == 2

    assert result.support_reactions[0].level == pytest.approx(3.0)
    assert result.support_reactions[1].level == pytest.approx(6.0)


def test_two_prop_wall_segment_actions_are_available():
    wall = make_two_prop_wall()

    pressure_function = make_triangular_earth_pressure_function(
        wall_height=wall.height,
        coefficient=0.5,
        unit_weight=20.0,
    )

    result = calculate_support_analysis(
        wall=wall,
        pressure_function=pressure_function,
    )

    for segment in result.segments:
        assert segment.height > 0

        assert isinstance(
            segment.shear_at_bottom,
            float,
        )

        assert isinstance(
            segment.shear_at_top,
            float,
        )

        assert isinstance(
            segment.moment_at_bottom,
            float,
        )

        assert isinstance(
            segment.moment_at_top,
            float,
        )


def test_three_prop_wall_creates_four_segments():
    wall = WallGeometry(
        height=12.0,
        top_thickness=0.225,
        base_thickness=0.35,
        toe_length=1.675,
        heel_length=1.675,
        base_width=3.5,
        foundation_depth=0.0,
        supports=[
            {
                "level": 3.0,
                "restraint": "prop",
            },
            {
                "level": 6.0,
                "restraint": "prop",
            },
            {
                "level": 9.0,
                "restraint": "prop",
            },
        ],
    )

    pressure_function = make_triangular_earth_pressure_function(
        wall_height=wall.height,
        coefficient=0.5,
        unit_weight=20.0,
    )

    result = calculate_support_analysis(
        wall=wall,
        pressure_function=pressure_function,
    )

    assert len(result.segments) == 4


def test_support_at_wall_top_is_not_allowed():
    wall = WallGeometry(
        height=9.0,
        top_thickness=0.225,
        base_thickness=0.35,
        toe_length=1.675,
        heel_length=1.675,
        base_width=3.5,
        foundation_depth=0.0,
        supports=[
            {
                "level": 9.0,
                "restraint": "prop",
            },
        ],
    )

    pressure_function = make_triangular_earth_pressure_function(
        wall_height=wall.height,
        coefficient=0.5,
        unit_weight=20.0,
    )

    with pytest.raises(ValueError):
        calculate_support_analysis(
            wall=wall,
            pressure_function=pressure_function,
        )


def test_segment_stem_design_uses_segment_actions():
    wall = make_two_prop_wall()

    pressure_function = make_triangular_earth_pressure_function(
        wall_height=wall.height,
        coefficient=0.5,
        unit_weight=20.0,
    )

    analysis = calculate_support_analysis(
        wall=wall,
        pressure_function=pressure_function,
    )

    segment = analysis.segments[0]

    result = calculate_stem_segment_design(
        segment=segment,
        wall_thickness_mm=225.0,
        cover_mm=40.0,
        concrete_grade=25.0,
        concrete_gamma=1.5,
        steel_grade=415.0,
        steel_gamma=1.15,
        external_bar_diameter_mm=25.0,
        external_spacing_mm=225.0,
        internal_bar_diameter_mm=20.0,
        internal_spacing_mm=225.0,
    )

    assert result.segment_number == 1

    assert result.bottom_elevation == pytest.approx(0.0)
    assert result.top_elevation == pytest.approx(3.0)

    assert result.external_moment >= 0.0
    assert result.internal_moment >= 0.0

    assert result.governing_shear >= 0.0

    assert result.shear_elevation in (
        pytest.approx(segment.bottom),
        pytest.approx(segment.top),
    )


def test_each_segment_gets_independent_design():
    wall = make_two_prop_wall()

    pressure_function = make_triangular_earth_pressure_function(
        wall_height=wall.height,
        coefficient=0.5,
        unit_weight=20.0,
    )

    analysis = calculate_support_analysis(
        wall=wall,
        pressure_function=pressure_function,
    )

    designs = [
        calculate_stem_segment_design(
            segment=segment,
            wall_thickness_mm=225.0,
            cover_mm=40.0,
            concrete_grade=25.0,
            concrete_gamma=1.5,
            steel_grade=415.0,
            steel_gamma=1.15,
            external_bar_diameter_mm=25.0,
            external_spacing_mm=225.0,
            internal_bar_diameter_mm=20.0,
            internal_spacing_mm=225.0,
        )
        for segment in analysis.segments
    ]

    assert len(designs) == 3

    assert [
        design.segment_number
        for design in designs
    ] == [1, 2, 3]

    assert [
        design.bottom_elevation
        for design in designs
    ] == pytest.approx([0.0, 3.0, 6.0])

    assert [
        design.top_elevation
        for design in designs
    ] == pytest.approx([3.0, 6.0, 9.0])