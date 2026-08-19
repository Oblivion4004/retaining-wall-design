import pytest

from backend.app.calculations.structural.stem import (
    calculate_stem_design,
)


def test_stem_minimum_reinforcement():
    result = calculate_stem_design(
        wall_thickness=225.0,
        cover=40.0,
        concrete_grade=35.0,
        concrete_gamma=1.5,
        steel_grade=460.0,
        steel_gamma=1.05,
        external_moment=96.05420357594056,
        internal_moment=77.64644501488128,
        external_shear=75.19,
        internal_shear=23.45,
        external_bar_diameter=25.0,
        external_spacing=225.0,
        internal_bar_diameter=20.0,
        internal_spacing=225.0,
    )

    assert result.minimum_steel == pytest.approx(
        292.5,
        rel=1e-5,
    )

    assert result.external.minimum_steel == pytest.approx(
        292.5,
        rel=1e-5,
    )

    assert result.internal.minimum_steel == pytest.approx(
        292.5,
        rel=1e-5,
    )


def test_stem_provided_reinforcement_matches_workbook():
    result = calculate_stem_design(
        wall_thickness=225.0,
        cover=40.0,
        concrete_grade=35.0,
        concrete_gamma=1.5,
        steel_grade=460.0,
        steel_gamma=1.05,
        external_moment=96.05420357594056,
        internal_moment=77.64644501488128,
        external_shear=75.19,
        internal_shear=23.45,
        external_bar_diameter=25.0,
        external_spacing=225.0,
        internal_bar_diameter=20.0,
        internal_spacing=225.0,
    )

    assert result.external.provided_steel == pytest.approx(
        2181.666666666667,
        rel=1e-5,
    )

    assert result.internal.provided_steel == pytest.approx(
        1396.2666666666667,
        rel=1e-5,
    )


def test_stem_effective_depth_matches_workbook():
    result = calculate_stem_design(
        wall_thickness=225.0,
        cover=40.0,
        concrete_grade=35.0,
        concrete_gamma=1.5,
        steel_grade=460.0,
        steel_gamma=1.05,
        external_moment=96.05420357594056,
        internal_moment=77.64644501488128,
        external_shear=75.19,
        internal_shear=23.45,
        external_bar_diameter=25.0,
        external_spacing=225.0,
        internal_bar_diameter=20.0,
        internal_spacing=225.0,
    )

    assert result.external.effective_depth == pytest.approx(
        172.5,
        rel=1e-5,
    )

    assert result.internal.effective_depth == pytest.approx(
        175.0,
        rel=1e-5,
    )


def test_stem_moment_resistance_matches_workbook():
    result = calculate_stem_design(
        wall_thickness=225.0,
        cover=40.0,
        concrete_grade=35.0,
        concrete_gamma=1.5,
        steel_grade=460.0,
        steel_gamma=1.05,
        external_moment=96.05420357594056,
        internal_moment=77.64644501488128,
        external_shear=75.19,
        internal_shear=23.45,
        external_bar_diameter=25.0,
        external_spacing=225.0,
        internal_bar_diameter=20.0,
        internal_spacing=225.0,
    )

    assert result.external.moment_resistance == pytest.approx(
        135.65489181078735,
        rel=1e-5,
    )

    assert result.internal.moment_resistance == pytest.approx(
        95.07992013014292,
        rel=1e-5,
    )


def test_stem_shear_capacity_matches_workbook():
    result = calculate_stem_design(
        wall_thickness=225.0,
        cover=40.0,
        concrete_grade=35.0,
        concrete_gamma=1.5,
        steel_grade=460.0,
        steel_gamma=1.05,
        external_moment=96.05420357594056,
        internal_moment=77.64644501488128,
        external_shear=75.19,
        internal_shear=23.45,
        external_bar_diameter=25.0,
        external_spacing=225.0,
        internal_bar_diameter=20.0,
        internal_spacing=225.0,
    )

    assert result.external.shear_capacity == pytest.approx(
        162.75447135277622,
        rel=1e-5,
    )

    assert result.internal.shear_capacity == pytest.approx(
        100.38052465782077,
        rel=1e-5,
    )


def test_stem_design_passes_legacy_benchmark():
    result = calculate_stem_design(
        wall_thickness=225.0,
        cover=40.0,
        concrete_grade=35.0,
        concrete_gamma=1.5,
        steel_grade=460.0,
        steel_gamma=1.05,
        external_moment=96.05420357594056,
        internal_moment=77.64644501488128,
        external_shear=75.19,
        internal_shear=23.45,
        external_bar_diameter=25.0,
        external_spacing=225.0,
        internal_bar_diameter=20.0,
        internal_spacing=225.0,
    )

    assert result.external.reinforcement_ok
    assert result.external.moment_ok
    assert result.external.shear_ok

    assert result.internal.reinforcement_ok
    assert result.internal.moment_ok
    assert result.internal.shear_ok