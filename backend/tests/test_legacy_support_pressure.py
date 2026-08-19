import pytest

from backend.app.calculations.supports.legacy_pressure import (
    make_legacy_wall_pressure_function,
)


def test_legacy_pressure_returns_zero_or_positive_pressure():
    pressure = make_legacy_wall_pressure_function(
        wall_height=6.0,
        friction_angle=30.0,
        soil_unit_weight=18.0,
        submerged_unit_weight=10.0,
        cohesion=0.0,
    )

    for elevation in (
        0.0,
        1.0,
        2.0,
        3.0,
        4.0,
        5.0,
        6.0,
    ):
        assert pressure(elevation) >= 0.0


def test_pressure_increases_toward_base():
    pressure = make_legacy_wall_pressure_function(
        wall_height=6.0,
        friction_angle=30.0,
        soil_unit_weight=18.0,
        submerged_unit_weight=10.0,
        cohesion=0.0,
    )

    assert pressure(0.0) > pressure(3.0)
    assert pressure(3.0) > pressure(6.0)


def test_groundwater_adds_water_pressure():
    dry_pressure = make_legacy_wall_pressure_function(
        wall_height=6.0,
        friction_angle=30.0,
        soil_unit_weight=18.0,
        submerged_unit_weight=10.0,
        cohesion=0.0,
        groundwater_elevation=0.0,
    )

    wet_pressure = make_legacy_wall_pressure_function(
        wall_height=6.0,
        friction_angle=30.0,
        soil_unit_weight=18.0,
        submerged_unit_weight=10.0,
        cohesion=0.0,
        groundwater_elevation=3.0,
    )

    assert wet_pressure(0.0) > dry_pressure(0.0)


def test_surcharge_increases_pressure():
    base_pressure = make_legacy_wall_pressure_function(
        wall_height=6.0,
        friction_angle=30.0,
        soil_unit_weight=18.0,
        submerged_unit_weight=10.0,
        cohesion=0.0,
    )

    surcharge_pressure = make_legacy_wall_pressure_function(
        wall_height=6.0,
        friction_angle=30.0,
        soil_unit_weight=18.0,
        submerged_unit_weight=10.0,
        cohesion=0.0,
        surcharge_dead=10.0,
    )

    assert surcharge_pressure(3.0) > base_pressure(3.0)


def test_invalid_elevation_is_rejected():
    pressure = make_legacy_wall_pressure_function(
        wall_height=6.0,
        friction_angle=30.0,
        soil_unit_weight=18.0,
        submerged_unit_weight=10.0,
        cohesion=0.0,
    )

    with pytest.raises(ValueError):
        pressure(-1.0)

    with pytest.raises(ValueError):
        pressure(7.0)
        