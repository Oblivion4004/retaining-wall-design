import pytest

from backend.app.calculations.structural.base_actions import (
    calculate_base_actions,
)


def test_base_actions_matches_legacy_workbook():
    result = calculate_base_actions(
        diagram_p77=1.6060631840073551,
        diagram_s77=80.51075376603,
        diagram_v77=0.0,

        stability_e32=-32.07498574936972,

        wall_load=100.0,
        wall_self_weight=17.009999999999998,
        earth_weight=6.45,
        water_weight=0.0,
        surcharge=1.5,
        line_load=20.0,

        bi_mm=150.0,
        tw_mm=225.0,
        tb_mm=350.0,
        qc=24.0,
        line_load_distance_mm=250.0,

        outer_effective_depth_mm=304.0,
        inner_effective_depth_mm=304.0,

        load_factor=1.5,
    )

    assert result.outer_shear == pytest.approx(
        10.353000000000002,
        rel=1e-5,
    )

    assert result.outer_moment == pytest.approx(
        1.6564697760110327,
        rel=1e-5,
    )

    assert result.inner_shear == pytest.approx(
        -71.39886935095501,
        rel=1e-5,
    )

    assert result.inner_moment == pytest.approx(
        49.76894840006561,
        rel=1e-5,
    )