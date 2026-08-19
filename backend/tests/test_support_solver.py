import pytest

from backend.app.calculations.supports.solver import (
    calculate_support_solver,
)


def test_solver_without_supports():
    result = calculate_support_solver(
        wall_height=9000.0,
        support_levels=(),
        lateral_load=20.0,
    )

    assert result.wall_height == pytest.approx(9000.0)

    assert result.support_levels == ()

    assert result.support_reactions == ()

    assert len(result.segments) == 1

    segment = result.segments[0]

    assert segment.bottom == pytest.approx(0.0)
    assert segment.top == pytest.approx(9000.0)
    assert segment.height == pytest.approx(9000.0)


def test_solver_with_one_support():
    result = calculate_support_solver(
        wall_height=9000.0,
        support_levels=(4500.0,),
        lateral_load=20.0,
    )

    assert result.support_levels == (
        4500.0,
    )

    assert len(result.support_reactions) == 1

    assert len(result.segments) == 2

    assert result.segments[0].bottom == pytest.approx(0.0)
    assert result.segments[0].top == pytest.approx(4500.0)

    assert result.segments[1].bottom == pytest.approx(4500.0)
    assert result.segments[1].top == pytest.approx(9000.0)


def test_solver_with_two_supports():
    result = calculate_support_solver(
        wall_height=9000.0,
        support_levels=(3000.0, 6000.0),
        lateral_load=20.0,
    )

    assert result.support_levels == (
        3000.0,
        6000.0,
    )

    assert len(result.support_reactions) == 2

    assert len(result.segments) == 3

    assert result.segments[0].height == pytest.approx(
        3000.0
    )

    assert result.segments[1].height == pytest.approx(
        3000.0
    )

    assert result.segments[2].height == pytest.approx(
        3000.0
    )


def test_support_levels_are_normalized():
    result = calculate_support_solver(
        wall_height=9000.0,
        support_levels=(
            6000.0,
            3000.0,
            6000.0,
        ),
        lateral_load=20.0,
    )

    assert result.support_levels == (
        3000.0,
        6000.0,
    )

    assert len(result.segments) == 3


def test_uniform_load_segment_resultant():
    result = calculate_support_solver(
        wall_height=9000.0,
        support_levels=(3000.0, 6000.0),
        lateral_load=20.0,
    )

    for segment in result.segments:
        expected_load = (
            20.0
            * segment.height
            / 1000.0
        )

        assert segment.shear_bottom == pytest.approx(
            expected_load
        )


def test_uniform_load_segment_moment():
    result = calculate_support_solver(
        wall_height=9000.0,
        support_levels=(3000.0, 6000.0),
        lateral_load=20.0,
    )

    for segment in result.segments:
        height_m = (
            segment.height / 1000.0
        )

        expected_moment = (
            20.0
            * height_m**2
            / 2.0
        )

        assert segment.moment_bottom == pytest.approx(
            expected_moment
        )


def test_invalid_wall_height():
    with pytest.raises(ValueError):
        calculate_support_solver(
            wall_height=0.0,
            support_levels=(),
            lateral_load=20.0,
        )


def test_invalid_support_at_top():
    with pytest.raises(ValueError):
        calculate_support_solver(
            wall_height=9000.0,
            support_levels=(9000.0,),
            lateral_load=20.0,
        )


def test_invalid_support_above_top():
    with pytest.raises(ValueError):
        calculate_support_solver(
            wall_height=9000.0,
            support_levels=(10000.0,),
            lateral_load=20.0,
        )


def test_invalid_support_at_base():
    with pytest.raises(ValueError):
        calculate_support_solver(
            wall_height=9000.0,
            support_levels=(0.0,),
            lateral_load=20.0,
        )


def test_invalid_negative_load():
    with pytest.raises(ValueError):
        calculate_support_solver(
            wall_height=9000.0,
            support_levels=(),
            lateral_load=-20.0,
        )