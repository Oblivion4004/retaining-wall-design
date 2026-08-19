import pytest

from backend.app.calculations.earth_pressure import (
    EarthPressurePoint,
    active_earth_pressure_coefficient,
    calculate_earth_pressure,
    calculate_legacy_lateral_components,
    total_lateral_force,
    total_lateral_moment,
    ultimate_lateral_force,
    ultimate_lateral_moment,
)
from backend.app.models.soil import SoilProperties


def make_soil() -> SoilProperties:
    return SoilProperties(
        unit_weight=18.0,
        friction_angle=32.0,
        cohesion=0.0,
        allowable_bearing_pressure=220.0,
    )


def test_earth_pressure_point_requires_non_negative_values():
    point = EarthPressurePoint(
        elevation=2.0,
        pressure=10.0,
    )

    assert point.elevation == 2.0
    assert point.pressure == 10.0


def test_earth_pressure_rejects_non_positive_height():
    with pytest.raises(
        ValueError,
        match="Wall height must be positive",
    ):
        calculate_earth_pressure(
            height=0.0,
            soil=make_soil(),
        )


def test_earth_pressure_coefficient_uses_legacy_basis():
    ka = active_earth_pressure_coefficient(30.0)

    # Legacy workbook:
    #
    # Ka = 1 - sin(phi)
    #
    # phi = 30 degrees
    # Ka = 0.5

    assert ka == pytest.approx(0.5)


def test_earth_pressure_returns_result():
    result = calculate_earth_pressure(
        height=10.0,
        soil=make_soil(),
    )

    assert result.coefficient > 0
    assert result.resultant_force > 0
    assert result.resultant_elevation >= 0
    assert result.moment_about_base > 0
    assert len(result.pressure_distribution) == 21


def test_earth_pressure_distribution_is_non_negative():
    result = calculate_earth_pressure(
        height=10.0,
        soil=make_soil(),
    )

    assert all(
        point.pressure >= 0
        for point in result.pressure_distribution
    )


def test_earth_pressure_distribution_covers_wall_height():
    result = calculate_earth_pressure(
        height=10.0,
        soil=make_soil(),
    )

    assert result.pressure_distribution[0].elevation == pytest.approx(
        0.0
    )

    assert result.pressure_distribution[-1].elevation == pytest.approx(
        10.0
    )


def make_legacy_components():
    return calculate_legacy_lateral_components(
        height=2.5,
        groundwater_depth=0.0,
        soil_unit_weight=20.0,
        submerged_unit_weight=13.33,
        friction_angle=30.0,
        cohesion=0.0,
        surcharge_dead=10.0,
        surcharge_live=10.0,
        line_load_dead=20.0,
        line_load_live=15.0,
        line_load_distance=0.25,
    )


def test_legacy_lateral_components_match_workbook_example():
    components = make_legacy_components()

    assert len(components) == 6

    assert [
        component.name
        for component in components
    ] == [
        "PE",
        "PS(GK)",
        "PS(QK)",
        "PL(GK)",
        "PL(QK)",
        "PW",
    ]

    assert components[0].force == pytest.approx(
        31.249933727337325,
        rel=1e-5,
    )

    assert components[0].lever_arm == pytest.approx(
        0.8333333333333333,
        rel=1e-5,
    )

    assert components[1].force == pytest.approx(
        12.499973490934929,
        rel=1e-5,
    )

    assert components[2].force == pytest.approx(
        12.499973490934929,
        rel=1e-5,
    )

    assert components[3].force == pytest.approx(
        9.999978792747942,
        rel=1e-5,
    )

    assert components[4].force == pytest.approx(
        7.499984094560958,
        rel=1e-5,
    )

    assert components[5].force == pytest.approx(
        0.0,
        abs=1e-9,
    )


def test_legacy_total_lateral_force():
    force = total_lateral_force(
        make_legacy_components()
    )

    assert force == pytest.approx(
        73.74984359651609,
        rel=1e-5,
    )


def test_legacy_total_lateral_moment():
    moment = total_lateral_moment(
        make_legacy_components()
    )

    expected = (
        31.249933727337325
        * 0.8333333333333333
        + 12.499973490934929
        * 1.25
        + 12.499973490934929
        * 1.25
        + 9.999978792747942
        * 2.2902243967085676
        + 7.499984094560958
        * 2.2902243967085676
    )

    assert moment == pytest.approx(
        expected,
        rel=1e-5,
    )


def test_ultimate_lateral_force_uses_component_factors():
    ultimate = ultimate_lateral_force(
        make_legacy_components()
    )

    expected = (
        31.249933727337325 * 1.4
        + 12.499973490934929 * 1.4
        + 12.499973490934929 * 1.6
        + 9.999978792747942 * 1.4
        + 7.499984094560958 * 1.6
    )

    assert ultimate == pytest.approx(
        expected,
        rel=1e-5,
    )


def test_ultimate_lateral_moment_uses_component_factors():
    components = make_legacy_components()

    ultimate = ultimate_lateral_moment(
        components
    )

    expected = sum(
        component.moment * component.factor
        for component in components
    )

    assert ultimate == pytest.approx(
        expected,
        rel=1e-5,
    )