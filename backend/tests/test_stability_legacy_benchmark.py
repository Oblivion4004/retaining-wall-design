import pytest

from backend.app.calculations.stability import calculate_stability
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


def calculate_legacy_example():
    return calculate_stability(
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


def test_legacy_vertical_force():
    result = calculate_legacy_example()

    assert result.vertical_force == pytest.approx(
        174.36,
        rel=1e-5,
    )


def test_legacy_vertical_moment():
    result = calculate_legacy_example()

    assert result.vertical_moment == pytest.approx(
        187.368625,
        rel=1e-5,
    )


def test_legacy_lateral_force():
    result = calculate_legacy_example()

    assert result.lateral_force == pytest.approx(
        73.7498436,
        rel=1e-5,
    )


def test_legacy_lateral_moment():
    result = calculate_legacy_example()

    expected = (
        31.249933727337325 * 0.8333333333333333
        + 12.499973490934929 * 1.25
        + 12.499973490934929 * 1.25
        + 9.999978792747942 * 2.2902243967085676
        + 7.499984094560958 * 2.2902243967085676
    )

    assert result.lateral_moment == pytest.approx(
        expected,
        rel=1e-5,
    )


def test_legacy_resultant_moment():
    result = calculate_legacy_example()

    expected = (
        187.36862499999998
        - 97.37038711279445
    )

    assert result.resultant_moment == pytest.approx(
        expected,
        rel=1e-5,
    )


def test_legacy_eccentricity():
    result = calculate_legacy_example()

    assert result.eccentricity == pytest.approx(
        0.946008298260754,
        rel=1e-5,
    )


def test_legacy_bearing_pressure():
    result = calculate_legacy_example()

    assert result.bearing_pressure == pytest.approx(
        144.57860665544464,
        rel=1e-5,
    )


def test_legacy_base_friction():
    result = calculate_legacy_example()

    assert result.base_friction == pytest.approx(
        -63.46201122549353,
        rel=1e-5,
    )


def test_legacy_sliding_factor_of_safety():
    result = calculate_legacy_example()

    assert result.sliding_factor_of_safety == pytest.approx(
        1.224563835513514,
        rel=1e-5,
    )