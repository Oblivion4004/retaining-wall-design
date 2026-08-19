import pytest

from backend.app.calculations.structural.heel import (
    calculate_heel_design,
)


def _calculate_heel_design(**overrides):
    inputs = {
        "thickness_mm": 350.0,
        "cover_mm": 40.0,
        "concrete_grade": 35.0,
        "concrete_gamma": 1.5,
        "steel_grade": 460.0,
        "steel_gamma": 1.05,
        # Legacy DESIGN!D97 and D96 values.
        "design_moment_kNm": 49.76894840006561,
        "design_shear_kN": -71.39886935095501,
        "bar_diameter_mm": 12.0,
        "spacing_mm": 225.0,
    }
    inputs.update(overrides)
    return calculate_heel_design(**inputs)


def test_heel_design_matches_legacy_inner_base_section():
    result = _calculate_heel_design()

    # Legacy DESIGN!G99, G102, G104, N104:N111, G107 and G111.
    assert result.minimum_steel == pytest.approx(455.0)
    assert result.provided_steel == pytest.approx(502.656)
    assert result.effective_depth == pytest.approx(304.0)
    assert result.neutral_axis_depth == pytest.approx(
        15.651115849324803
    )
    assert result.lever_arm == pytest.approx(288.8)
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


def test_heel_minimum_steel_uses_inner_base_threshold():
    result = _calculate_heel_design(steel_grade=459.0)

    # DESIGN!G99 uses FY < 460, unlike the outer-base rule.
    assert result.minimum_steel == pytest.approx(840.0)


def test_heel_reinforcement_check_can_fail():
    result = _calculate_heel_design(
        bar_diameter_mm=8.0,
        spacing_mm=500.0,
    )

    assert result.provided_steel < result.minimum_steel
    assert not result.reinforcement_ok


def test_heel_moment_check_can_fail():
    result = _calculate_heel_design(design_moment_kNm=64.0)

    assert not result.moment_ok


def test_heel_shear_check_can_fail():
    result = _calculate_heel_design(design_shear_kN=127.0)

    assert not result.shear_ok


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"thickness_mm": 0.0}, "Heel thickness"),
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
def test_heel_design_rejects_invalid_inputs(overrides, message):
    with pytest.raises(ValueError, match=message):
        _calculate_heel_design(**overrides)
