import pytest

from backend.app.calculations.supports.pressure import (
    make_triangular_earth_pressure_function,
)


def test_triangular_pressure_is_maximum_at_base():
    pressure = make_triangular_earth_pressure_function(
        wall_height=9.0,
        coefficient=1.0 / 3.0,
        unit_weight=20.0,
    )

    assert pressure(0.0) == pytest.approx(60.0)
    assert pressure(9.0) == pytest.approx(0.0)


def test_triangular_pressure_decreases_linearly():
    pressure = make_triangular_earth_pressure_function(
        wall_height=9.0,
        coefficient=1.0 / 3.0,
        unit_weight=20.0,
    )

    assert pressure(3.0) == pytest.approx(40.0)
    assert pressure(6.0) == pytest.approx(20.0)


def test_negative_elevation_is_rejected():
    pressure = make_triangular_earth_pressure_function(
        wall_height=9.0,
        coefficient=1.0 / 3.0,
        unit_weight=20.0,
    )

    with pytest.raises(ValueError):
        pressure(-1.0)


def test_elevation_above_wall_is_rejected():
    pressure = make_triangular_earth_pressure_function(
        wall_height=9.0,
        coefficient=1.0 / 3.0,
        unit_weight=20.0,
    )

    with pytest.raises(ValueError):
        pressure(10.0)
