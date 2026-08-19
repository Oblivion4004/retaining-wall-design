from backend.app.services.design_service import calculate_design
from backend.app.models.project import Project
from backend.app.models.materials import MaterialProperties
from backend.app.models.soil import SoilProperties
from backend.app.models.wall import WallGeometry
from backend.app.models.loads import LoadCase
from backend.app.models.enums import LoadCategory


def make_legacy_project() -> Project:
    return Project(
        name="RCC61 Legacy Benchmark",

        wall=WallGeometry(
            height=2.5,
            top_thickness=0.225,
            base_thickness=0.35,
            toe_length=1.675,
            heel_length=1.675,
            base_width=3.5,
            foundation_depth=0.0,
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

        loads=[
            LoadCase(
                name="Dead surcharge",
                category=LoadCategory.DEAD,
                magnitude=10.0,
            ),
            LoadCase(
                name="Live surcharge",
                category=LoadCategory.LIVE,
                magnitude=10.0,
            ),
            LoadCase(
                name="Dead line load",
                category=LoadCategory.DEAD,
                magnitude=20.0,
                line_load_distance=0.25,
            ),
            LoadCase(
                name="Live line load",
                category=LoadCategory.LIVE,
                magnitude=15.0,
                line_load_distance=0.25,
            ),
            LoadCase(
                name="Dead wall load",
                category=LoadCategory.DEAD,
                magnitude=50.0,
            ),
            LoadCase(
                name="Live wall load",
                category=LoadCategory.LIVE,
                magnitude=50.0,
            ),
        ],
    )


def test_print_legacy_design_service_chain():
    project = make_legacy_project()

    result = calculate_design(project)

    print("\n========== DESIGN SERVICE ==========")

    print("\n--- WEIGHTS ---")
    for item in result.weights:
        print(item.name, item.value, item.unit)

    print("\n--- STABILITY ---")
    for item in result.stability:
        print(item.name, item.value, item.unit)

    print("\n--- HEEL ---")
    for item in result.heel_design:
        print(item.name, item.value, item.unit)

    print("\n--- TOE ---")
    for item in result.toe_design:
        print(item.name, item.value, item.unit)

    print("\n--- SLENDERNESS ---")
    for item in result.slenderness:
        print(item.name, item.value, item.limit, item.status)

    assert result.overall_status is not None