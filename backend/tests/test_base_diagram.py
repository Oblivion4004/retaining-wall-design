import pytest

from backend.app.calculations.structural.base_diagram import (
    calculate_base_diagram,
)


def test_base_diagram_returns_50_strips():

    result = calculate_base_diagram(
        base_width_m=3.5,
        wall_thickness_m=0.225,
        toe_length_m=1.675,
        heel_length_m=1.675,
        total_vertical_force_kN=174.36,
        eccentricity_m=0.946008298260754,
        max_bearing_pressure_kPa=144.57860665544464,
    )

    assert result.strip_count == 50

    assert result.strip_width == pytest.approx(
        3.5 / 50.0
    )

    assert result.total_reaction > 0


def test_base_diagram_zero_eccentricity():

    result = calculate_base_diagram(
        base_width_m=3.5,
        wall_thickness_m=0.225,
        toe_length_m=1.675,
        heel_length_m=1.675,
        total_vertical_force_kN=174.36,
        eccentricity_m=0.0,
        max_bearing_pressure_kPa=49.817142857,
    )

    assert result.total_reaction == pytest.approx(
        174.36,
        rel=1e-5,
    )


def test_base_diagram_rejects_invalid_width():

    with pytest.raises(ValueError):
        calculate_base_diagram(
            base_width_m=0.0,
            wall_thickness_m=0.225,
            toe_length_m=1.675,
            heel_length_m=1.675,
            total_vertical_force_kN=174.36,
            eccentricity_m=0.0,
            max_bearing_pressure_kPa=100.0,
        )


def test_base_diagram_rejects_invalid_strip_count():

    with pytest.raises(ValueError):
        calculate_base_diagram(
            base_width_m=3.5,
            wall_thickness_m=0.225,
            toe_length_m=1.675,
            heel_length_m=1.675,
            total_vertical_force_kN=174.36,
            eccentricity_m=0.0,
            max_bearing_pressure_kPa=100.0,
            strip_count=0,
        )

def test_base_diagram_matches_legacy_rcc61_benchmark():

    result = calculate_base_diagram(
        base_width_m=3.5,
        wall_thickness_m=0.225,
        toe_length_m=1.675,
        heel_length_m=1.675,
        total_vertical_force_kN=174.36,
        eccentricity_m=0.946008298260754,
        max_bearing_pressure_kPa=144.57860665544464,
    )

    assert result.pressure_moment == pytest.approx(
        1.6060631840073551,
        rel=1e-5,
    )

    assert result.heel_reaction == pytest.approx(
        80.51075376603,
        rel=1e-5,
    )

    assert result.toe_reaction == pytest.approx(
        0.0,
        abs=1e-10,
    )

    assert result.total_reaction == pytest.approx(
        174.36,
        rel=1e-5,
    )