import pytest

from backend.app.models.wall import WallGeometry
from backend.app.models.support import WallSupport
from backend.app.models.soil import SoilProperties
from backend.app.models.materials import MaterialProperties
from backend.app.models.project import Project
from backend.app.services.design_service import calculate_design


def make_multi_support_project():
    return Project(
        name="Multi Support Test",

        wall=WallGeometry(
            height=6.0,
            top_thickness=0.225,
            base_thickness=0.35,
            toe_length=1.675,
            heel_length=1.675,
            base_width=3.5,
            foundation_depth=0.0,
            supports=[
                WallSupport(
                    level=2.0,
                    restraint="prop",
                ),
                WallSupport(
                    level=4.0,
                    restraint="prop",
                ),
            ],
        ),

        soil=SoilProperties(
            unit_weight=20.0,
            friction_angle=30.0,
            cohesion=0.0,
            allowable_bearing_pressure=150.0,
            saturation_unit_weight=13.33,
        ),

        materials=MaterialProperties(
            concrete_grade="M25",
            concrete_density=24.0,
            steel_grade="Fe415",
            cover=40.0,
        ),

        loads=[],
    )


def test_design_service_accepts_multiple_supports():
    project = make_multi_support_project()

    result = calculate_design(project)

    assert result is not None
    assert result.overall_status is not None


def test_design_service_returns_three_slenderness_segments():
    project = make_multi_support_project()

    result = calculate_design(project)

    assert len(result.slenderness) == 3


def test_design_service_slenderness_segments_are_present():
    project = make_multi_support_project()

    result = calculate_design(project)

    names = [
        item.name
        for item in result.slenderness
    ]

    assert names == [
        "Segment 1 slenderness ratio",
        "Segment 2 slenderness ratio",
        "Segment 3 slenderness ratio",
    ]


def test_each_segment_has_independent_slenderness_check():
    project = make_multi_support_project()

    result = calculate_design(project)

    assert len(result.slenderness) == 3

    for item in result.slenderness:
        assert item.value > 0
        assert item.limit == pytest.approx(15.0)
        assert item.status is not None
        assert item.details is not None


def test_segment_details_contain_correct_levels():
    project = make_multi_support_project()

    result = calculate_design(project)

    details = [
        item.details
        for item in result.slenderness
    ]

    assert "0 m to 2 m" in details[0]
    assert "2 m to 4 m" in details[1]
    assert "4 m to 6 m" in details[2]


def test_multiple_supports_do_not_collapse_to_single_segment():
    project = make_multi_support_project()

    result = calculate_design(project)

    assert len(result.slenderness) > 1