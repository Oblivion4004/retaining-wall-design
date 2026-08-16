import pytest
from pydantic import ValidationError

from backend.app.models import Project, WallGeometry
from backend.app.models.enums import LoadCategory, SupportType, WallType
from backend.app.models.segments import WallSegment, generate_wall_segments
from backend.app.models.supports import Support


def make_project(**overrides):
    data = {
        "name": "Test wall",
        "wall": {
            "height": 10.0,
            "top_thickness": 0.3,
            "base_thickness": 0.6,
            "toe_length": 1.2,
            "heel_length": 2.5,
            "base_width": 3.7,
            "foundation_depth": 0.8,
        },
        "soil": {
            "unit_weight": 18.0,
            "friction_angle": 32.0,
            "cohesion": 0.0,
            "allowable_bearing_pressure": 220.0,
        },
        "materials": {
            "concrete_grade": "M30",
            "concrete_density": 25.0,
            "steel_grade": "Fe500",
            "cover": 0.05,
        },
        "supports": [
            {"elevation": 1.5, "support_type": SupportType.PROP.value},
            {"elevation": 4.0, "support_type": SupportType.PROP.value},
            {"elevation": 6.5, "support_type": SupportType.PROP.value},
            {"elevation": 8.5, "support_type": SupportType.PROP.value},
        ],
        "loads": [
            {"name": "Surcharge", "category": LoadCategory.SURCHARGE.value, "magnitude": 10.0}
        ],
    }
    data.update(overrides)
    return Project(**data)


def test_project_accepts_arbitrary_supports_and_wall_height():
    project = make_project()

    assert project.wall.height == 10.0
    assert len(project.supports) == 4
    assert project.wall.wall_type == WallType.CANTILEVER


def test_unknown_fields_are_rejected():
    with pytest.raises(ValidationError):
        WallGeometry(height=10.0, top_thickness=0.3, base_thickness=0.6, toe_length=1.2, heel_length=2.5, base_width=3.7, foundation_depth=0.8, unexpected_field=True)


def test_invalid_unit_system_is_rejected():
    with pytest.raises(ValidationError):
        make_project(unit_system="US")


def test_negative_wall_height_is_rejected():
    with pytest.raises(ValidationError):
        make_project(wall={"height": -1.0, "top_thickness": 0.3, "base_thickness": 0.6, "toe_length": 1.2, "heel_length": 2.5, "base_width": 3.7, "foundation_depth": 0.8})


def test_zero_wall_thickness_is_rejected():
    with pytest.raises(ValidationError):
        make_project(wall={"height": 10.0, "top_thickness": 0.0, "base_thickness": 0.6, "toe_length": 1.2, "heel_length": 2.5, "base_width": 3.7, "foundation_depth": 0.8})


def test_support_above_wall_height_is_rejected():
    with pytest.raises(ValidationError):
        make_project(supports=[{"elevation": 10.5, "support_type": SupportType.PROP.value}])


def test_negative_support_elevation_is_rejected():
    with pytest.raises(ValidationError):
        make_project(supports=[{"elevation": -1.0, "support_type": SupportType.PROP.value}])


def test_duplicate_support_elevations_are_rejected():
    with pytest.raises(ValidationError):
        make_project(supports=[
            {"elevation": 2.0, "support_type": SupportType.PROP.value},
            {"elevation": 2.0, "support_type": SupportType.PROP.value},
        ])


def test_supports_are_normalized_to_ascending_elevation_order():
    project = make_project(supports=[
        {"elevation": 8.5, "support_type": SupportType.PROP.value},
        {"elevation": 1.5, "support_type": SupportType.PROP.value},
        {"elevation": 4.0, "support_type": SupportType.PROP.value},
    ])

    assert [support.elevation for support in project.supports] == [1.5, 4.0, 8.5]


def test_segment_generation_for_four_supports():
    segments = generate_wall_segments(10.0, [
        {"elevation": 1.5, "support_type": SupportType.PROP.value},
        {"elevation": 4.0, "support_type": SupportType.PROP.value},
        {"elevation": 6.5, "support_type": SupportType.PROP.value},
        {"elevation": 8.5, "support_type": SupportType.PROP.value},
    ])

    assert len(segments) == 5
    assert [segment.start_elevation for segment in segments] == [0.0, 1.5, 4.0, 6.5, 8.5]
    assert [segment.end_elevation for segment in segments] == [1.5, 4.0, 6.5, 8.5, 10.0]
    assert all(isinstance(segment, WallSegment) for segment in segments)


def test_segment_support_references_are_assigned():
    segments = generate_wall_segments(10.0, [
        {"elevation": 1.5, "support_type": SupportType.PROP.value},
        {"elevation": 4.0, "support_type": SupportType.PROP.value},
        {"elevation": 6.5, "support_type": SupportType.PROP.value},
        {"elevation": 8.5, "support_type": SupportType.PROP.value},
    ])

    assert segments[0].upper_support is not None and segments[0].upper_support.elevation == 1.5
    assert segments[1].lower_support is not None and segments[1].lower_support.elevation == 1.5
    assert segments[1].upper_support is not None and segments[1].upper_support.elevation == 4.0
    assert segments[-1].lower_support is not None and segments[-1].lower_support.elevation == 8.5
    assert segments[-1].upper_support is None


def test_support_order_independence_and_boundary_supports():
    segments = generate_wall_segments(10.0, [
        {"elevation": 8.5, "support_type": SupportType.PROP.value},
        {"elevation": 1.5, "support_type": SupportType.PROP.value},
        {"elevation": 4.0, "support_type": SupportType.PROP.value},
    ])

    assert [segment.start_elevation for segment in segments] == [0.0, 1.5, 4.0, 8.5]
    assert [segment.end_elevation for segment in segments] == [1.5, 4.0, 8.5, 10.0]


def test_boundary_supports_do_not_create_zero_length_segments():
    segments = generate_wall_segments(10.0, [
        {"elevation": 0.0, "support_type": SupportType.PROP.value},
        {"elevation": 4.0, "support_type": SupportType.PROP.value},
        {"elevation": 10.0, "support_type": SupportType.PROP.value},
    ])

    assert [segment.start_elevation for segment in segments] == [0.0, 4.0]
    assert [segment.end_elevation for segment in segments] == [4.0, 10.0]

    assert segments[0].upper_support is not None and segments[0].upper_support.elevation == 4.0
    assert segments[0].lower_support is not None
    assert segments[0].lower_support.elevation == 0.0

    assert segments[-1].upper_support is not None
    assert segments[-1].upper_support.elevation == 10.0

def test_groundwater_outside_valid_range_is_rejected():
    with pytest.raises(ValidationError):
        make_project(groundwater=10.5)


def test_invalid_load_elevation_range_is_rejected():
    with pytest.raises(ValidationError):
        make_project(loads=[{"name": "Bad load", "category": LoadCategory.SURCHARGE.value, "magnitude": 5.0, "start_elevation": 4.0, "end_elevation": 3.0}])


def test_invalid_soil_values_are_rejected():
    with pytest.raises(ValidationError):
        make_project(soil={"unit_weight": 0.0, "friction_angle": 32.0, "cohesion": 0.0, "allowable_bearing_pressure": 220.0})


@pytest.mark.parametrize(
    "support_elevations, expected_segments",
    [
        ([], 1),
        ([4.0], 2),
        ([3.0, 7.0], 3),
        ([1.5, 4.0, 6.5, 8.5], 5),
        ([0.5, 1.5, 2.5, 3.5, 4.5, 5.5], 7),
    ],
)
def test_multiple_support_configurations(support_elevations, expected_segments):
    segments = generate_wall_segments(10.0, [
        {"elevation": elevation, "support_type": SupportType.PROP.value}
        for elevation in support_elevations
    ])

    assert len(segments) == expected_segments


def test_twenty_meter_wall_has_no_hidden_height_limit():
    project = make_project(wall={"height": 20.0, "top_thickness": 0.3, "base_thickness": 0.6, "toe_length": 1.2, "heel_length": 2.5, "base_width": 3.7, "foundation_depth": 0.8}, supports=[{"elevation": 12.0, "support_type": SupportType.PROP.value}])

    assert project.wall.height == 20.0
    assert len(project.supports) == 1
    assert [segment.end_elevation for segment in generate_wall_segments(20.0, project.supports)] == [12.0, 20.0]


def test_support_above_wall_height_is_rejected():
    supports = [
        Support(elevation=4.0),
        Support(elevation=12.0),
    ]

    with pytest.raises(ValueError, match="exceeds wall height"):
        generate_wall_segments(
            height=10.0,
            supports=supports,
        )


def test_segment_generation_rejects_duplicate_support_elevations():
    supports = [
        Support(elevation=4.0),
        Support(elevation=4.0),
    ]

    with pytest.raises(ValueError, match="Duplicate support elevation"):
        generate_wall_segments(
            height=10.0,
            supports=supports,
        )


def test_boundary_supports_are_preserved():
    lower = Support(elevation=0.0)
    middle = Support(elevation=4.0)
    upper = Support(elevation=10.0)

    segments = generate_wall_segments(
        height=10.0,
        supports=[upper, lower, middle],
    )

    assert len(segments) == 2

    assert segments[0].lower_support == lower
    assert segments[0].upper_support == middle

    assert segments[1].lower_support == middle
    assert segments[1].upper_support == upper


def test_multiple_supports_create_segments():
    supports = [
        Support(elevation=1.5),
        Support(elevation=4.0),
        Support(elevation=6.5),
        Support(elevation=8.5),
    ]

    segments = generate_wall_segments(
        height=10.0,
        supports=supports,
    )

    assert [
        (segment.start_elevation, segment.end_elevation)
        for segment in segments
    ] == [
        (0.0, 1.5),
        (1.5, 4.0),
        (4.0, 6.5),
        (6.5, 8.5),
        (8.5, 10.0),
    ]
