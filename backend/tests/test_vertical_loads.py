import pytest

from backend.app.calculations.weights import (
    calculate_vertical_loads,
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


def test_vertical_loads_calculate():
    result = calculate_vertical_loads(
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

    assert result.total_force > 0
    assert result.total_moment > 0

    names = [
        component.name
        for component in result.components
    ]

    assert names == [
        "Wall load",
        "Wall (self weight)",
        "Base",
        "Earth",
        "Water",
        "Surcharge",
        "Line load",
    ]


def test_base_self_weight_matches_legacy_geometry():
    result = calculate_vertical_loads(
        wall=make_wall(),
        soil=make_soil(),
        materials=make_materials(),
    )

    base = result.components[2]

    assert base.force == pytest.approx(
        29.4,
        rel=1e-9,
    )

    assert base.moment == pytest.approx(
        0.0,
        abs=1e-12,
    )


def test_groundwater_creates_water_weight():
    result = calculate_vertical_loads(
        wall=make_wall(),
        soil=make_soil(),
        materials=make_materials(),
        groundwater_elevation=1.5,
    )

    water = result.components[4]

    assert water.force > 0