import pytest

from backend.app.calculations.water_pressure import (
    calculate_water_pressure,
)


def test_no_groundwater_produces_zero_water_force():
    result = calculate_water_pressure(
        wall_height=10.0,
        groundwater_elevation=None,
    )

    assert result.water_depth == 0.0
    assert result.resultant_force == 0.0
    assert result.resultant_elevation == 0.0
    assert result.moment_about_base == 0.0


def test_water_pressure_matches_legacy_equation():
    result = calculate_water_pressure(
        wall_height=10.0,
        groundwater_elevation=4.0,
    )

    # PW = 10 * H² / 2
    assert result.water_depth == pytest.approx(4.0)
    assert result.resultant_force == pytest.approx(80.0)

    # LW = H / 3
    assert result.resultant_elevation == pytest.approx(4.0 / 3.0)

    assert result.moment_about_base == pytest.approx(
        80.0 * (4.0 / 3.0)
    )


def test_groundwater_above_wall_is_rejected():
    with pytest.raises(ValueError, match="must not exceed"):
        calculate_water_pressure(
            wall_height=10.0,
            groundwater_elevation=12.0,
        )


def test_negative_groundwater_is_rejected():
    with pytest.raises(ValueError, match="non-negative"):
        calculate_water_pressure(
            wall_height=10.0,
            groundwater_elevation=-1.0,
        )


def test_non_positive_wall_height_is_rejected():
    with pytest.raises(ValueError, match="Wall height must be positive"):
        calculate_water_pressure(
            wall_height=0.0,
            groundwater_elevation=0.0,
        )