import pytest

from backend.app.calculations.supports.reactions import (
    calculate_support_reactions,
)


def test_no_supports_behaves_as_fixed_base_cantilever():
    result = calculate_support_reactions(
        wall_height=9000.0,
        support_levels=(),
        lateral_load=20.0,
    )

    expected_load = 20.0 * 9.0
    expected_moment = 20.0 * 9.0**2 / 2.0

    assert result.support_reactions == ()

    assert result.base_shear == pytest.approx(
        expected_load,
        rel=1e-5,
    )

    assert result.base_moment == pytest.approx(
        expected_moment,
        rel=1e-5,
    )


def test_one_prop_creates_one_reaction():
    result = calculate_support_reactions(
        wall_height=9000.0,
        support_levels=(4500.0,),
        lateral_load=20.0,
    )

    assert len(result.support_reactions) == 1

    reaction = result.support_reactions[0]

    assert reaction.level == pytest.approx(
        4.5
    )

    assert reaction.reaction > 0.0


def test_two_props_create_two_reactions():
    result = calculate_support_reactions(
        wall_height=9000.0,
        support_levels=(3000.0, 6000.0),
        lateral_load=20.0,
    )

    assert len(result.support_reactions) == 2

    assert result.support_reactions[0].level == pytest.approx(
        3.0
    )

    assert result.support_reactions[1].level == pytest.approx(
        6.0
    )

    assert result.support_reactions[0].reaction > 0.0
    assert result.support_reactions[1].reaction > 0.0


def test_three_props_create_three_reactions():
    result = calculate_support_reactions(
        wall_height=12000.0,
        support_levels=(
            3000.0,
            6000.0,
            9000.0,
        ),
        lateral_load=20.0,
    )

    assert len(result.support_reactions) == 3

    assert all(
        reaction.reaction > 0.0
        for reaction in result.support_reactions
    )


def test_support_reactions_satisfy_horizontal_equilibrium():
    result = calculate_support_reactions(
        wall_height=9000.0,
        support_levels=(3000.0, 6000.0),
        lateral_load=20.0,
    )

    assert result.total_support_reaction == pytest.approx(
        result.total_applied_load,
        rel=1e-8,
        abs=1e-8,
    )

    assert result.equilibrium_error == pytest.approx(
        0.0,
        abs=1e-8,
    )


def test_sections_match_support_levels():
    result = calculate_support_reactions(
        wall_height=9000.0,
        support_levels=(3000.0, 6000.0),
        lateral_load=20.0,
    )

    assert len(result.sections) == 3

    assert result.sections[0].bottom == pytest.approx(
        0.0
    )

    assert result.sections[0].top == pytest.approx(
        3.0
    )

    assert result.sections[1].bottom == pytest.approx(
        3.0
    )

    assert result.sections[1].top == pytest.approx(
        6.0
    )

    assert result.sections[2].bottom == pytest.approx(
        6.0
    )

    assert result.sections[2].top == pytest.approx(
        9.0
    )


def test_support_order_is_normalized():
    result = calculate_support_reactions(
        wall_height=9000.0,
        support_levels=(
            6000.0,
            3000.0,
            6000.0,
        ),
        lateral_load=20.0,
    )

    assert result.support_levels == (
        3.0,
        6.0,
    )

    assert len(result.support_reactions) == 2


def test_invalid_support_level():
    with pytest.raises(ValueError):
        calculate_support_reactions(
            wall_height=9000.0,
            support_levels=(9000.0,),
            lateral_load=20.0,
        )


def test_support_above_wall_is_rejected():
    with pytest.raises(ValueError):
        calculate_support_reactions(
            wall_height=9000.0,
            support_levels=(10000.0,),
            lateral_load=20.0,
        )


def test_support_at_base_is_rejected():
    with pytest.raises(ValueError):
        calculate_support_reactions(
            wall_height=9000.0,
            support_levels=(0.0,),
            lateral_load=20.0,
        )


def test_negative_lateral_load_is_rejected():
    with pytest.raises(ValueError):
        calculate_support_reactions(
            wall_height=9000.0,
            support_levels=(),
            lateral_load=-20.0,
        )