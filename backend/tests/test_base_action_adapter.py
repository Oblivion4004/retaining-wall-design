# test_base_action_adapter.py

import pytest

from backend.app.calculations.structural.base_actions import (
    calculate_base_actions,
)
from backend.app.calculations.structural.base_diagram import (
    BaseDiagramResult,
)
from backend.app.calculations.structural.base_action_adapter import (
    calculate_base_actions_from_diagram,
)


def make_legacy_diagram():
    return BaseDiagramResult(
        pressure_moment=1.6060631840073551,
        heel_reaction=80.51075376603,
        toe_reaction=0.0,
        strip_width=3.5 / 50.0,
        strip_count=50,
        total_reaction=174.36,
    )


def test_adapter_matches_legacy_base_actions():

    result = calculate_base_actions_from_diagram(
        diagram=make_legacy_diagram(),

        stability_e32=-32.07498574936972,

        wall_load=100.0,
        wall_self_weight=17.009999999999998,
        earth_weight=6.45,
        water_weight=0.0,
        surcharge=1.5,
        line_load=20.0,

        base_width_m=3.5,
        wall_thickness_m=0.225,
        base_thickness_m=0.35,
        toe_length_m=1.675,
        heel_length_m=1.675,
        concrete_unit_weight=24.0,
        line_load_distance_m=0.25,

        outer_effective_depth_m=0.304,
        inner_effective_depth_m=0.304,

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