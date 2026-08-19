import pytest

from backend.app.calculations.structural.toe import (
    calculate_toe_design,
)


def _calculate_toe_design(**overrides):
    inputs = {
        "thickness_mm": 350.0,
        "cover_mm": 40.0,
        "concrete_grade": 35.0,
        "concrete_gamma": 1.5,
        "steel_grade": 460.0,
        "steel_gamma": 1.05,
        # Legacy DESIGN!D74 and D73 values.
        "design_moment_kNm": 1.6564697760110327,
        "design_shear_kN": 10.353000000000002,
        "bar_diameter_mm": 12.0,
        "spacing_mm": 225.0,
    }
    inputs.update(overrides)
    return calculate_toe_design(**inputs)


def test_toe_design_matches_legacy_outer_base_section():
    result = _calculate_toe_design()

    # Legacy DESIGN!G76, G79, G81, N81:N88, G84 and G86:G88.
    assert result.minimum_steel == pytest.approx(455.0)
    assert result.provided_steel == pytest.approx(502.656)
    assert result.effective_depth == pytest.approx(304.0)
    assert result.neutral_axis_depth == pytest.approx(
        15.651115849324803
    )
    assert result.lever_arm == pytest.approx(288.8)
    assert result.compression_steel == pytest.approx(0.0)
    assert result.moment_resistance == pytest.approx(
        63.596994560000006
    )
    assert result.reinforcement_ratio == pytest.approx(
        0.0016534736842105263
    )
    assert result.shear_stress == pytest.approx(
        0.41561288158484544
    )
    assert result.shear_capacity == pytest.approx(
        126.34631600179301
    )
    assert result.reinforcement_ok
    assert result.moment_ok
    assert result.shear_ok


def test_toe_minimum_steel_uses_outer_base_threshold():
    result = _calculate_toe_design(steel_grade=424.0)

    # DESIGN!G76 uses FY < 425, unlike the heel rule.
    assert result.minimum_steel == pytest.approx(840.0)


def test_toe_reinforcement_check_can_fail():
    result = _calculate_toe_design(
        bar_diameter_mm=8.0,
        spacing_mm=500.0,
    )

    assert result.provided_steel < result.minimum_steel
    assert not result.reinforcement_ok


def test_toe_moment_check_can_fail():
    result = _calculate_toe_design(design_moment_kNm=64.0)

    assert not result.moment_ok


def test_toe_shear_check_can_fail():
    result = _calculate_toe_design(design_shear_kN=127.0)

    assert not result.shear_ok


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"thickness_mm": 0.0}, "Toe thickness"),
        ({"cover_mm": -1.0}, "Cover"),
        ({"concrete_grade": 0.0}, "Concrete grade"),
        ({"concrete_gamma": 0.0}, "Concrete partial factor"),
        ({"steel_grade": 0.0}, "Steel grade"),
        ({"steel_gamma": 0.0}, "Steel partial factor"),
        ({"bar_diameter_mm": 0.0}, "Bar diameter"),
        ({"spacing_mm": 0.0}, "Bar spacing"),
        (
            {"thickness_mm": 40.0, "cover_mm": 40.0},
            "Effective depth",
        ),
    ],
)
def test_toe_design_rejects_invalid_inputs(overrides, message):
    with pytest.raises(ValueError, match=message):
        _calculate_toe_design(**overrides)
