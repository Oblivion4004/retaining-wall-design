import pytest

from backend.app.calculations.structural.footing import (
    calculate_footing_section,
)


def test_footing_section_matches_legacy_workbook():

    result = calculate_footing_section(
        thickness_mm=350.0,
        cover_mm=40.0,
        concrete_grade=35.0,
        concrete_gamma=1.5,
        steel_grade=460.0,
        steel_gamma=1.05,
        design_moment_kNm=1.6564697760110327,
        design_shear_kN=10.353000000000002,
        bar_diameter_mm=12.0,
        spacing_mm=225.0,
    )

    assert result.minimum_steel == pytest.approx(
        455.0,
        rel=1e-5,
    )

    assert result.provided_steel == pytest.approx(
        502.656,
        rel=1e-5,
    )

    assert result.effective_depth == pytest.approx(
        304.0,
        rel=1e-5,
    )

    assert result.neutral_axis_depth == pytest.approx(
        15.651115849324803,
        rel=1e-5,
    )

    assert result.lever_arm == pytest.approx(
        288.8,
        rel=1e-5,
    )

    assert result.moment_resistance == pytest.approx(
        63.596994560000006,
        rel=1e-5,
    )

    assert result.shear_stress == pytest.approx(
        0.41561288158484544,
        rel=1e-5,
    )

    assert result.shear_capacity == pytest.approx(
        126.34631600179301,
        rel=1e-5,
    )

    assert result.reinforcement_ok
    assert result.moment_ok
    assert result.shear_ok