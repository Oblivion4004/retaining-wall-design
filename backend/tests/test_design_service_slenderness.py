import pytest

from backend.app.models.enums import CheckStatus, SupportType
from backend.app.models.project import Project
from backend.app.services.design_service import calculate_design


def _project(*, height=3.0, supports=()):
    return Project(
        name="Slenderness integration wall",
        wall={
            "height": height,
            "top_thickness": 0.3,
            "base_thickness": 0.6,
            "toe_length": 1.0,
            "heel_length": 1.0,
            "base_width": 2.3,
            "foundation_depth": 0.5,
        },
        soil={
            "unit_weight": 18.0,
            "friction_angle": 32.0,
            "cohesion": 0.0,
            "allowable_bearing_pressure": 220.0,
        },
        materials={
            "concrete_grade": "M30",
            "concrete_density": 25.0,
            "steel_grade": "Fe500",
            "cover": 40.0,
        },
        supports=[
            {
                "elevation": elevation,
                "support_type": SupportType.PROP.value,
            }
            for elevation in supports
        ],
    )


def _slenderness_checks(results):
    return [
        check
        for check in results.slenderness
        if check.name.endswith("slenderness ratio")
    ]


def test_service_adds_one_slenderness_check_for_a_wall_without_supports():
    results = calculate_design(_project())

    checks = _slenderness_checks(results)

    assert len(checks) == 1
    assert checks[0].name == "Segment 1 slenderness ratio"
    assert checks[0].value == pytest.approx(8.1)
    assert checks[0].limit == pytest.approx(15.0)
    assert checks[0].status == CheckStatus.PASS
    assert checks[0].governing
    assert "0 m to 3 m" in checks[0].details


def test_service_adds_n_plus_one_slenderness_checks_for_supports():
    results = calculate_design(
        _project(height=12.0, supports=(3.0, 6.0, 9.0))
    )

    checks = _slenderness_checks(results)

    assert len(checks) == 4
    assert [check.name for check in checks] == [
        "Segment 1 slenderness ratio",
        "Segment 2 slenderness ratio",
        "Segment 3 slenderness ratio",
        "Segment 4 slenderness ratio",
    ]
    assert "0 m to 3 m" in checks[0].details
    assert "3 m to 6 m" in checks[1].details
    assert "6 m to 9 m" in checks[2].details
    assert "9 m to 12 m" in checks[3].details
    assert [check.governing for check in checks] == [
        False,
        True,
        False,
        False,
    ]


def test_failed_slenderness_changes_overall_status_to_fail():
    results = calculate_design(_project(height=12.0))

    checks = _slenderness_checks(results)

    assert len(checks) == 1
    assert checks[0].status == CheckStatus.FAIL
    assert results.overall_status == CheckStatus.FAIL
