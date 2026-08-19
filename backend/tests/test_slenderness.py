import pytest

from backend.app.calculations.structural.slenderness import (
    calculate_segment_slenderness,
)
from backend.app.models.support import WallSupport
from backend.app.models.wall import WallGeometry


def _wall(*, height=12.0, supports=()):
    return WallGeometry(
        height=height,
        top_thickness=0.3,
        base_thickness=0.6,
        toe_length=1.0,
        heel_length=1.0,
        base_width=2.3,
        foundation_depth=0.5,
        supports=list(supports),
    )


def _supports(*levels):
    return [WallSupport(level=level) for level in levels]


def test_wall_with_zero_supports_has_one_segment():
    results = calculate_segment_slenderness(wall=_wall())

    assert len(results) == 1
    assert results[0].lower_elevation_m == pytest.approx(0.0)
    assert results[0].upper_elevation_m == pytest.approx(12.0)
    assert results[0].segment_height_m == pytest.approx(12.0)
    assert results[0].design_span_m == pytest.approx(11.7)
    assert results[0].effective_height_m == pytest.approx(10.53)
    assert results[0].slenderness_ratio == pytest.approx(35.1)
    assert not results[0].slenderness_ok


def test_wall_with_one_support_has_two_segments():
    results = calculate_segment_slenderness(
        wall=_wall(supports=_supports(6.0))
    )

    assert len(results) == 2
    assert [result.segment_height_m for result in results] == [
        pytest.approx(6.0),
        pytest.approx(6.0),
    ]
    assert results[0].upper_restraint == "prop"
    assert results[1].lower_restraint == "prop"


def test_wall_with_two_supports_has_three_segments():
    results = calculate_segment_slenderness(
        wall=_wall(supports=_supports(4.0, 8.0))
    )

    assert len(results) == 3
    assert [result.segment_height_m for result in results] == [
        pytest.approx(4.0),
        pytest.approx(4.0),
        pytest.approx(4.0),
    ]


def test_three_supports_create_independent_segment_checks():
    results = calculate_segment_slenderness(
        wall=_wall(supports=_supports(3.0, 6.0, 9.0))
    )

    assert len(results) == 4
    assert [
        (result.lower_elevation_m, result.upper_elevation_m)
        for result in results
    ] == [
        (0.0, 3.0),
        (3.0, 6.0),
        (6.0, 9.0),
        (9.0, 12.0),
    ]
    assert [result.segment_height_m for result in results] == [
        pytest.approx(3.0),
        pytest.approx(3.0),
        pytest.approx(3.0),
        pytest.approx(3.0),
    ]
    assert results[0].slenderness_ratio == pytest.approx(8.1)
    assert all(
        result.slenderness_ratio == pytest.approx(9.0)
        for result in results[1:]
    )
    assert all(result.slenderness_ok for result in results)


def test_arbitrary_support_count_and_unsorted_levels_are_normalized():
    results = calculate_segment_slenderness(
        wall=_wall(supports=_supports(10.0, 2.0, 7.0, 4.0))
    )

    assert len(results) == 5
    assert [
        (result.lower_elevation_m, result.upper_elevation_m)
        for result in results
    ] == [
        (0.0, 2.0),
        (2.0, 4.0),
        (4.0, 7.0),
        (7.0, 10.0),
        (10.0, 12.0),
    ]


def test_uneven_support_spacing_preserves_each_segment_height():
    results = calculate_segment_slenderness(
        wall=_wall(supports=_supports(2.0, 7.0, 10.0))
    )

    assert [result.segment_height_m for result in results] == [
        pytest.approx(2.0),
        pytest.approx(5.0),
        pytest.approx(3.0),
        pytest.approx(2.0),
    ]


def test_fixed_restraints_are_exposed_without_changing_legacy_factor():
    results = calculate_segment_slenderness(
        wall=_wall(
            supports=[
                WallSupport(level=4.0, restraint="fixed"),
                WallSupport(level=8.0, restraint="prop"),
            ]
        )
    )

    assert results[0].upper_restraint == "fixed"
    assert results[1].lower_restraint == "fixed"
    assert results[1].upper_restraint == "prop"
    assert all(
        result.effective_height_factor == pytest.approx(0.9)
        for result in results
    )


def test_support_at_wall_top_is_rejected_to_avoid_zero_height_segment():
    with pytest.raises(ValueError, match="below"):
        calculate_segment_slenderness(
            wall=_wall(supports=_supports(12.0))
        )


def test_invalid_wall_height_is_rejected():
    wall = _wall()
    object.__setattr__(wall, "height", 0.0)

    with pytest.raises(ValueError, match="Wall height"):
        calculate_segment_slenderness(wall=wall)


def test_invalid_wall_thickness_is_rejected():
    with pytest.raises(ValueError, match="Wall thickness"):
        calculate_segment_slenderness(
            wall=_wall(),
            wall_thickness_mm=0.0,
        )


def test_base_segment_with_no_clear_design_span_is_rejected():
    with pytest.raises(ValueError, match="design span"):
        calculate_segment_slenderness(
            wall=_wall(height=0.3),
        )
