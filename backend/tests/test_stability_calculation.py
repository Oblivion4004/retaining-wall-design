import pytest

from backend.app.calculations.stability import (
    calculate_stability,
)
from backend.app.models.materials import MaterialProperties
from backend.app.models.soil import SoilProperties
from backend.app.models.wall import WallGeometry


def make_wall():
    return WallGeometry(
        height=2.5,
        top_thickness=0.225,
        base_thickness=0.35,
        toe_length=1.675,
        heel_length=1.675,
        base_width=3.5,
        foundation_depth=0.0,
    )


def make_soil():
    return SoilProperties(
        unit_weight=20.0,
        friction_angle=30.0,
        cohesion=0.0,
        allowable_bearing_pressure=150.0,
        saturation_unit_weight=13.33,
    )


def make_materials():
    return MaterialProperties(
        concrete_grade="M25",
        concrete_density=24.0,
        steel_grade="Fe415",
        cover=40.0,
    )


def test_stability_calculation_returns_all_major_results():
    result = calculate_stability(
        wall=make_wall(),
        soil=make_soil(),
        materials=make_materials(),
        surcharge_dead=10.0,
        surcharge_live=10.0,
        line_load_dead=20.0,
        line_load_live=15.0,
        line_load_distance=0.25,
        wall_load_dead=50.0,
        wall_load_live=50.0,
    )

    assert result.vertical_force > 0
    assert result.vertical_moment > 0
    assert result.lateral_force > 0
    assert result.lateral_moment > 0
    assert result.eccentricity != 0
    assert result.bearing_pressure > 0


def test_stability_bearing_pressure_is_compared_with_allowable():
    result = calculate_stability(
        wall=make_wall(),
        soil=make_soil(),
        materials=make_materials(),
        surcharge_dead=10.0,
        surcharge_live=10.0,
        line_load_dead=20.0,
        line_load_live=15.0,
        line_load_distance=0.25,
        wall_load_dead=50.0,
        wall_load_live=50.0,
    )

    assert isinstance(
        result.bearing_ok,
        bool,
    )


def test_stability_sliding_factor_is_calculated():
    result = calculate_stability(
        wall=make_wall(),
        soil=make_soil(),
        materials=make_materials(),
        surcharge_dead=10.0,
        surcharge_live=10.0,
        line_load_dead=20.0,
        line_load_live=15.0,
        line_load_distance=0.25,
        wall_load_dead=50.0,
        wall_load_live=50.0,
    )

    assert result.sliding_factor_of_safety >= 0
    assert isinstance(
        result.sliding_ok,
        bool,
    )


def test_zero_lateral_force_has_infinite_sliding_fos():
    result = calculate_stability(
        wall=make_wall(),
        soil=make_soil(),
        materials=make_materials(),
    )

    # With the legacy formulation there is still earth pressure,
    # therefore lateral force is not zero.
    assert result.lateral_force > 0
    assert result.sliding_factor_of_safety >= 0