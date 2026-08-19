from __future__ import annotations

from backend.app.models.support import WallSupport

from backend.app.calculations.earth_pressure import (
    calculate_earth_pressure,
)

from backend.app.calculations.structural.base_diagram import (
    calculate_base_diagram,
)

from backend.app.calculations.structural.base_action_adapter import (
    calculate_base_actions_from_diagram,
)

from backend.app.calculations.structural.heel import (
    calculate_heel_design,
)

from backend.app.calculations.structural.toe import (
    calculate_toe_design,
)

from backend.app.calculations.water_pressure import (
    calculate_water_pressure,
)

from backend.app.calculations.structural.stem import (
    calculate_stem_design,
)

from backend.app.calculations.structural.stem_segments import (
    calculate_stem_segment_design,
)
from backend.app.calculations.structural.slenderness import (
    calculate_segment_slenderness,
)

from backend.app.calculations.weights import (
    calculate_vertical_loads,
)
from backend.app.calculations.stability import (
    calculate_stability,
)
from backend.app.calculations.supports.analysis import (
    calculate_support_analysis,
)
from backend.app.calculations.supports.pressure import (
    make_triangular_earth_pressure_function,
)
from backend.app.models.enums import CheckStatus
from backend.app.models.project import Project
from backend.app.models.results import (
    CalculationCheck,
    CalculationResults,
)


def _status_from_bool(value: bool) -> CheckStatus:
    return (
        CheckStatus.PASS
        if value
        else CheckStatus.FAIL
    )


def _concrete_grade_value(grade: str) -> float:
    """
    Convert concrete grade notation such as M25 to 25.
    """
    value = grade.strip().upper()

    if value.startswith("M"):
        value = value[1:]

    return float(value)


def _steel_grade_value(grade: str) -> float:
    """
    Convert steel grade notation such as Fe415 to 415.
    """
    value = grade.strip().upper()

    if value.startswith("FE"):
        value = value[2:]

    return float(value)

def _vertical_component_force(
    vertical,
    name: str,
) -> float:
    for component in vertical.components:
        if component.name == name:
            return component.force

    raise ValueError(
        f"Vertical load component not found: {name}"
    )

# _load_values()

def _load_values(project: Project) -> dict[str, float]:
    surcharge_dead = 0.0
    surcharge_live = 0.0

    line_load_dead = 0.0
    line_load_live = 0.0

    wall_load_dead = 0.0
    wall_load_live = 0.0

    line_load_distance: float | None = None

    for load in project.loads:

        name = load.name.lower()

        # -----------------------------------------------------
        # SURCHARGE
        # -----------------------------------------------------

        if "surcharge" in name:

            if load.category.value == "DEAD":
                surcharge_dead += load.magnitude

            elif load.category.value == "LIVE":
                surcharge_live += load.magnitude

        # -----------------------------------------------------
        # LINE LOAD
        # -----------------------------------------------------

        elif "line" in name:

            if load.line_load_distance is not None:

                if line_load_distance is None:
                    line_load_distance = (
                        load.line_load_distance
                    )

                elif (
                    abs(
                        load.line_load_distance
                        - line_load_distance
                    )
                    > 1e-9
                ):
                    raise ValueError(
                        "All line loads must use the same "
                        "line_load_distance."
                    )

            if load.category.value == "DEAD":
                line_load_dead += load.magnitude

            elif load.category.value == "LIVE":
                line_load_live += load.magnitude

        # -----------------------------------------------------
        # WALL LOAD
        # -----------------------------------------------------

        elif "wall load" in name:

            if load.category.value == "DEAD":
                wall_load_dead += load.magnitude

            elif load.category.value == "LIVE":
                wall_load_live += load.magnitude

    return {
        "surcharge_dead": surcharge_dead,
        "surcharge_live": surcharge_live,

        "line_load_dead": line_load_dead,
        "line_load_live": line_load_live,

        "wall_load_dead": wall_load_dead,
        "wall_load_live": wall_load_live,

        "line_load_distance": (
            line_load_distance
            if line_load_distance is not None
            else 0.0
        ),
    }


def calculate_design(
    project: Project,
) -> CalculationResults:

    load_values = _load_values(project)

    groundwater = project.groundwater

    # ---------------------------------------------------------
    # EARTH PRESSURE
    # ---------------------------------------------------------

    earth = calculate_earth_pressure(
        height=project.wall.height,
        soil=project.soil,
    )

    # ---------------------------------------------------------
    # WATER PRESSURE
    # ---------------------------------------------------------

    water = calculate_water_pressure(
        wall_height=project.wall.height,
        groundwater_elevation=groundwater,
    )

    # ---------------------------------------------------------
    # VERTICAL LOADS
    # ---------------------------------------------------------

    vertical = calculate_vertical_loads(
        wall=project.wall,
        soil=project.soil,
        materials=project.materials,
        groundwater_elevation=groundwater,

        surcharge_dead=load_values["surcharge_dead"],
        surcharge_live=load_values["surcharge_live"],

        line_load_dead=load_values["line_load_dead"],
        line_load_live=load_values["line_load_live"],
        line_load_distance=load_values["line_load_distance"],

        wall_load_dead=load_values["wall_load_dead"],
        wall_load_live=load_values["wall_load_live"],
    )

    # ---------------------------------------------------------
    # GLOBAL STABILITY
    # ---------------------------------------------------------

    stability = calculate_stability(
        wall=project.wall,
        soil=project.soil,
        materials=project.materials,
        groundwater_elevation=groundwater,

        surcharge_dead=load_values["surcharge_dead"],
        surcharge_live=load_values["surcharge_live"],

        line_load_dead=load_values["line_load_dead"],
        line_load_live=load_values["line_load_live"],
        line_load_distance=load_values["line_load_distance"],

        wall_load_dead=load_values["wall_load_dead"],
        wall_load_live=load_values["wall_load_live"],
    )

    results = CalculationResults()

    concrete_grade = _concrete_grade_value(
        project.materials.concrete_grade
    )

    steel_grade = _steel_grade_value(
        project.materials.steel_grade
    )

    # ---------------------------------------------------------
    # GEOMETRY
    # ---------------------------------------------------------

    results.geometry.extend(
        [
            CalculationCheck(
                name="Wall height",
                value=project.wall.height,
                unit="m",
            ),
            CalculationCheck(
                name="Base width",
                value=project.wall.base_width,
                unit="m",
            ),
        ]
    )

    # ---------------------------------------------------------
    # EARTH PRESSURE
    # ---------------------------------------------------------

    results.earth_pressure.extend(
        [
            CalculationCheck(
                name="Active earth pressure coefficient",
                value=earth.coefficient,
                unit="-",
            ),
            CalculationCheck(
                name="Earth pressure resultant",
                value=earth.resultant_force,
                unit="kN/m",
            ),
            CalculationCheck(
                name="Earth pressure moment",
                value=earth.moment_about_base,
                unit="kNm/m",
            ),
        ]
    )

    # ---------------------------------------------------------
    # WATER / LOAD RESULTS
    # ---------------------------------------------------------

    results.loads.extend(
        [
            CalculationCheck(
                name="Water resultant",
                value=water.resultant_force,
                unit="kN/m",
            ),
            CalculationCheck(
                name="Water moment",
                value=water.moment_about_base,
                unit="kNm/m",
            ),
        ]
    )

    # ---------------------------------------------------------
    # VERTICAL LOADS
    # ---------------------------------------------------------

    results.weights.extend(
        [
            CalculationCheck(
                name="Total vertical load",
                value=vertical.total_force,
                unit="kN/m",
            ),
            CalculationCheck(
                name="Total vertical moment",
                value=vertical.total_moment,
                unit="kNm/m",
            ),
        ]
    )

    # ---------------------------------------------------------
    # GLOBAL STABILITY
    # ---------------------------------------------------------

    results.stability.extend(
        [
            CalculationCheck(
                name="Bearing pressure",
                value=stability.bearing_pressure,
                limit=project.soil.allowable_bearing_pressure,
                unit="kPa",
                status=_status_from_bool(
                    stability.bearing_ok
                ),
            ),
            CalculationCheck(
                name="Sliding factor of safety",
                value=stability.sliding_factor_of_safety,
                limit=1.5,
                unit="-",
                status=_status_from_bool(
                    stability.sliding_ok
                ),
            ),
            CalculationCheck(
                name="Eccentricity",
                value=stability.eccentricity,
                unit="m",
            ),
            CalculationCheck(
                name="Lateral force",
                value=stability.lateral_force,
                unit="kN/m",
            ),
            CalculationCheck(
                name="Lateral moment",
                value=stability.lateral_moment,
                unit="kNm/m",
            ),
        ]
    )

    # ---------------------------------------------------------
    # BASE DIAGRAM
    # ---------------------------------------------------------

    base_diagram = calculate_base_diagram(
        base_width_m=project.wall.base_width,
        wall_thickness_m=project.wall.top_thickness,
        toe_length_m=project.wall.toe_length,
        heel_length_m=project.wall.heel_length,
        total_vertical_force_kN=vertical.total_force,
        eccentricity_m=stability.eccentricity,
        max_bearing_pressure_kPa=stability.bearing_pressure,
    )

    # ---------------------------------------------------------
    # BASE ACTIONS
    # ---------------------------------------------------------

    base_actions = calculate_base_actions_from_diagram(
        diagram=base_diagram,

        stability_e32=stability.resultant_moment,

        wall_load=_vertical_component_force(
            vertical,
            "Wall load",
        ),

        wall_self_weight=_vertical_component_force(
            vertical,
            "Wall (self weight)",
        ),

        earth_weight=_vertical_component_force(
            vertical,
            "Earth",
        ),

        water_weight=_vertical_component_force(
            vertical,
            "Water",
        ),

        surcharge=_vertical_component_force(
            vertical,
            "Surcharge",
        ),

        line_load=_vertical_component_force(
            vertical,
            "Line load",
        ),

        base_width_m=project.wall.base_width,

        wall_thickness_m=project.wall.top_thickness,

        base_thickness_m=project.wall.base_thickness,

        toe_length_m=project.wall.toe_length,

        heel_length_m=project.wall.heel_length,

        concrete_unit_weight=project.materials.concrete_density,

        line_load_distance_m=(
            load_values["line_load_distance"]
        ),

        outer_effective_depth_m=(
            project.wall.base_thickness
            - project.materials.cover / 1000.0
            - 12.0 / 2000.0
        ),

        inner_effective_depth_m=(
            project.wall.base_thickness
            - project.materials.cover / 1000.0
            - 12.0 / 2000.0
        ),

        load_factor=1.5,
    )

    # ---------------------------------------------------------
    # HEEL DESIGN
    # ---------------------------------------------------------

    heel_design = calculate_heel_design(
        thickness_mm=(
            project.wall.base_thickness * 1000.0
        ),
        cover_mm=project.materials.cover,

        concrete_grade=concrete_grade,
        concrete_gamma=1.5,

        steel_grade=steel_grade,
        steel_gamma=1.05,

        design_moment_kNm=(
            base_actions.inner_moment
        ),

        design_shear_kN=(
            base_actions.inner_shear
        ),

        bar_diameter_mm=12.0,
        spacing_mm=225.0,
    )

    results.heel_design.extend(
        [
            CalculationCheck(
                name="Heel minimum steel",
                value=heel_design.minimum_steel,
                unit="mm2/m",
            ),
            CalculationCheck(
                name="Heel provided steel",
                value=heel_design.provided_steel,
                unit="mm2/m",
                limit=heel_design.minimum_steel,
                status=_status_from_bool(
                    heel_design.reinforcement_ok
                ),
            ),
            CalculationCheck(
                name="Heel effective depth",
                value=heel_design.effective_depth,
                unit="mm",
            ),
            CalculationCheck(
                name="Heel neutral axis depth",
                value=heel_design.neutral_axis_depth,
                unit="mm",
            ),
            CalculationCheck(
                name="Heel lever arm",
                value=heel_design.lever_arm,
                unit="mm",
            ),
            CalculationCheck(
                name="Heel moment resistance",
                value=heel_design.moment_resistance,
                unit="kNm/m",
                limit=abs(base_actions.inner_moment),
                status=_status_from_bool(
                    heel_design.moment_ok
                ),
            ),
            CalculationCheck(
                name="Heel reinforcement ratio",
                value=heel_design.reinforcement_ratio,
                unit="-",
            ),
            CalculationCheck(
                name="Heel shear stress",
                value=heel_design.shear_stress,
                unit="N/mm2",
            ),
            CalculationCheck(
                name="Heel shear capacity",
                value=heel_design.shear_capacity,
                unit="kN/m",
                limit=abs(base_actions.inner_shear),
                status=_status_from_bool(
                    heel_design.shear_ok
                ),
            ),
        ]
    )

    # ---------------------------------------------------------
    # TOE DESIGN
    # ---------------------------------------------------------

    toe_design = calculate_toe_design(
        thickness_mm=(
            project.wall.base_thickness * 1000.0
        ),
        cover_mm=project.materials.cover,

        concrete_grade=concrete_grade,
        concrete_gamma=1.5,

        steel_grade=steel_grade,
        steel_gamma=1.05,

        design_moment_kNm=(
            base_actions.outer_moment
        ),

        design_shear_kN=(
            base_actions.outer_shear
        ),

        bar_diameter_mm=12.0,
        spacing_mm=225.0,
    )

    results.toe_design.extend(
        [
            CalculationCheck(
                name="Toe minimum steel",
                value=toe_design.minimum_steel,
                unit="mm2/m",
            ),
            CalculationCheck(
                name="Toe provided steel",
                value=toe_design.provided_steel,
                unit="mm2/m",
                limit=toe_design.minimum_steel,
                status=_status_from_bool(
                    toe_design.reinforcement_ok
                ),
            ),
            CalculationCheck(
                name="Toe effective depth",
                value=toe_design.effective_depth,
                unit="mm",
            ),
            CalculationCheck(
                name="Toe neutral axis depth",
                value=toe_design.neutral_axis_depth,
                unit="mm",
            ),
            CalculationCheck(
                name="Toe lever arm",
                value=toe_design.lever_arm,
                unit="mm",
            ),
            CalculationCheck(
                name="Toe moment resistance",
                value=toe_design.moment_resistance,
                unit="kNm/m",
                limit=abs(base_actions.outer_moment),
                status=_status_from_bool(
                    toe_design.moment_ok
                ),
            ),
            CalculationCheck(
                name="Toe reinforcement ratio",
                value=toe_design.reinforcement_ratio,
                unit="-",
            ),
            CalculationCheck(
                name="Toe shear stress",
                value=toe_design.shear_stress,
                unit="N/mm2",
            ),
            CalculationCheck(
                name="Toe shear capacity",
                value=toe_design.shear_capacity,
                unit="kN/m",
                limit=abs(base_actions.outer_shear),
                status=_status_from_bool(
                    toe_design.shear_ok
                ),
            ),
        ]
    )

    # ---------------------------------------------------------
    # MULTI-SUPPORT WALL ANALYSIS
    # ---------------------------------------------------------

    slenderness_wall = project.wall
    support_analysis = None

    if project.supports:

        wall_supports = [
            WallSupport(
                level=support.elevation,
                restraint=(
                    "fixed"
                    if support.support_type.value == "FIXED"
                    else "prop"
                ),
                stiffness=support.stiffness,
            )
            for support in project.supports
        ]

        for support in wall_supports:
            if support.level >= project.wall.height:
                raise ValueError(
                    "Support elevation must be below the wall top."
                )

        earth_pressure_function = (
            make_triangular_earth_pressure_function(
                wall_height=project.wall.height,
                coefficient=earth.coefficient,
                unit_weight=project.soil.unit_weight,
            )
        )

        supported_wall = project.wall.model_copy(
            update={
                "supports": wall_supports,
            }
        )

        slenderness_wall = supported_wall

        support_analysis = calculate_support_analysis(
            wall=supported_wall,
            pressure_function=earth_pressure_function,
        )

        for reaction in support_analysis.support_reactions:
            results.support_reactions.append(
                CalculationCheck(
                    name=(
                        f"Support reaction at "
                        f"{reaction.level:g} m"
                    ),
                    value=reaction.reaction,
                    unit="kN/m",
                )
            )

        for segment in support_analysis.segments:
            results.wall_actions.extend(
                [
                    CalculationCheck(
                        name=(
                            f"Segment {segment.level_index} "
                            "bottom shear"
                        ),
                        value=segment.shear_at_bottom,
                        unit="kN/m",
                    ),
                    CalculationCheck(
                        name=(
                            f"Segment {segment.level_index} "
                            "top shear"
                        ),
                        value=segment.shear_at_top,
                        unit="kN/m",
                    ),
                    CalculationCheck(
                        name=(
                            f"Segment {segment.level_index} "
                            "bottom moment"
                        ),
                        value=segment.moment_at_bottom,
                        unit="kNm/m",
                    ),
                    CalculationCheck(
                        name=(
                            f"Segment {segment.level_index} "
                            "top moment"
                        ),
                        value=segment.moment_at_top,
                        unit="kNm/m",
                    ),
                ]
            )

        results.wall_actions.extend(
            [
                CalculationCheck(
                    name="Maximum positive stem moment",
                    value=support_analysis.maximum_positive_moment,
                    unit="kNm/m",
                    governing=True,
                ),
                CalculationCheck(
                    name="Positive moment level",
                    value=support_analysis.positive_moment_level,
                    unit="m",
                ),
                CalculationCheck(
                    name="Maximum negative stem moment",
                    value=support_analysis.maximum_negative_moment,
                    unit="kNm/m",
                    governing=True,
                ),
                CalculationCheck(
                    name="Negative moment level",
                    value=support_analysis.negative_moment_level,
                    unit="m",
                ),
            ]
        )

    # ---------------------------------------------------------
    # SEGMENT-LEVEL SLENDERNESS
    # ---------------------------------------------------------

    slenderness_results = calculate_segment_slenderness(
        wall=slenderness_wall,
    )

    governing_slenderness = max(
        slenderness_results,
        key=lambda result: result.slenderness_ratio,
    )

    for slenderness in slenderness_results:
        results.slenderness.append(
            CalculationCheck(
                name=(
                    f"Segment {slenderness.segment_number} "
                    "slenderness ratio"
                ),
                value=slenderness.slenderness_ratio,
                limit=slenderness.slenderness_limit,
                unit="-",
                status=_status_from_bool(
                    slenderness.slenderness_ok
                ),
                governing=(
                    slenderness.segment_number
                    == governing_slenderness.segment_number
                ),
                details=(
                    f"{slenderness.lower_elevation_m:g} m to "
                    f"{slenderness.upper_elevation_m:g} m; "
                    f"segment height "
                    f"{slenderness.segment_height_m:g} m; "
                    f"design span "
                    f"{slenderness.design_span_m:g} m; "
                    f"effective height "
                    f"{slenderness.effective_height_m:g} m; "
                    f"restraints: "
                    f"{slenderness.lower_restraint} / "
                    f"{slenderness.upper_restraint}"
                ),
            )
        )

    # ---------------------------------------------------------
    # STEM RCC DESIGN
    # ---------------------------------------------------------

    concrete_grade = _concrete_grade_value(
        project.materials.concrete_grade
    )

    steel_grade = _steel_grade_value(
        project.materials.steel_grade
    )

    # ---------------------------------------------------------
    # MULTI-SUPPORT STEM
    #
    # Each wall segment is designed independently using the
    # structural actions calculated for that segment.
    # ---------------------------------------------------------

    if project.supports:

        if not support_analysis.segments:
            raise ValueError(
                "Stem design requires at least one wall segment."
            )

        segment_designs = []

        for segment in support_analysis.segments:

            segment_design = calculate_stem_segment_design(
                segment=segment,
                wall_thickness_mm=(
                    project.wall.top_thickness * 1000.0
                ),
                cover_mm=project.materials.cover,
                concrete_grade=concrete_grade,
                concrete_gamma=1.5,
                steel_grade=steel_grade,
                steel_gamma=1.15,

                external_bar_diameter_mm=25.0,
                external_spacing_mm=225.0,

                internal_bar_diameter_mm=20.0,
                internal_spacing_mm=225.0,
            )

            segment_designs.append(
                segment_design
            )

        # -----------------------------------------------------
        # SEGMENT DESIGN RESULTS
        # -----------------------------------------------------

        for segment_design in segment_designs:

            number = segment_design.segment_number

            design = segment_design.design

            # ---------------------------------------------
            # Segment geometry / actions
            # ---------------------------------------------

            results.stem_design.extend(
                [
                    CalculationCheck(
                        name=(
                            f"Segment {number} "
                            f"external design moment"
                        ),
                        value=segment_design.external_moment,
                        unit="kNm/m",
                        governing=(
                            segment_design.external_moment
                            == max(
                                item.external_moment
                                for item in segment_designs
                            )
                        ),
                    ),

                    CalculationCheck(
                        name=(
                            f"Segment {number} "
                            f"internal design moment"
                        ),
                        value=segment_design.internal_moment,
                        unit="kNm/m",
                        governing=(
                            segment_design.internal_moment
                            == max(
                                item.internal_moment
                                for item in segment_designs
                            )
                        ),
                    ),

                    CalculationCheck(
                        name=(
                            f"Segment {number} "
                            f"governing shear"
                        ),
                        value=segment_design.governing_shear,
                        unit="kN/m",
                    ),

                    CalculationCheck(
                        name=(
                            f"Segment {number} "
                            f"shear elevation"
                        ),
                        value=segment_design.shear_elevation,
                        unit="m",
                    ),

                    # -----------------------------------------
                    # External face
                    # -----------------------------------------

                    CalculationCheck(
                        name=(
                            f"Segment {number} "
                            f"external minimum steel"
                        ),
                        value=design.external.minimum_steel,
                        unit="mm2/m",
                    ),

                    CalculationCheck(
                        name=(
                            f"Segment {number} "
                            f"external provided steel"
                        ),
                        value=design.external.provided_steel,
                        unit="mm2/m",
                        limit=design.external.minimum_steel,
                        status=_status_from_bool(
                            design.external.reinforcement_ok
                        ),
                    ),

                    CalculationCheck(
                        name=(
                            f"Segment {number} "
                            f"external moment resistance"
                        ),
                        value=design.external.moment_resistance,
                        unit="kNm/m",
                        limit=design.external.design_moment,
                        status=_status_from_bool(
                            design.external.moment_ok
                        ),
                    ),

                    CalculationCheck(
                        name=(
                            f"Segment {number} "
                            f"external shear capacity"
                        ),
                        value=design.external.shear_capacity,
                        unit="kN/m",
                        limit=design.external.shear_demand,
                        status=_status_from_bool(
                            design.external.shear_ok
                        ),
                    ),

                    # -----------------------------------------
                    # Internal face
                    # -----------------------------------------

                    CalculationCheck(
                        name=(
                            f"Segment {number} "
                            f"internal minimum steel"
                        ),
                        value=design.internal.minimum_steel,
                        unit="mm2/m",
                    ),

                    CalculationCheck(
                        name=(
                            f"Segment {number} "
                            f"internal provided steel"
                        ),
                        value=design.internal.provided_steel,
                        unit="mm2/m",
                        limit=design.internal.minimum_steel,
                        status=_status_from_bool(
                            design.internal.reinforcement_ok
                        ),
                    ),

                    CalculationCheck(
                        name=(
                            f"Segment {number} "
                            f"internal moment resistance"
                        ),
                        value=design.internal.moment_resistance,
                        unit="kNm/m",
                        limit=design.internal.design_moment,
                        status=_status_from_bool(
                            design.internal.moment_ok
                        ),
                    ),

                    CalculationCheck(
                        name=(
                            f"Segment {number} "
                            f"internal shear capacity"
                        ),
                        value=design.internal.shear_capacity,
                        unit="kN/m",
                        limit=design.internal.shear_demand,
                        status=_status_from_bool(
                            design.internal.shear_ok
                        ),
                    ),
                ]
            )

    # ---------------------------------------------------------
    # SINGLE CANTILEVER STEM
    #
    # Preserve the existing legacy stem design path when
    # there are no horizontal supports.
    # ---------------------------------------------------------

    else:

        external_moment = abs(
            earth.moment_about_base
        )

        internal_moment = 0.0

        external_shear = abs(
            earth.resultant_force
        )

        internal_shear = 0.0

        stem_design = calculate_stem_design(
            wall_thickness=(
                project.wall.top_thickness * 1000.0
            ),
            cover=project.materials.cover,
            concrete_grade=concrete_grade,
            concrete_gamma=1.5,
            steel_grade=steel_grade,
            steel_gamma=1.15,

            external_moment=external_moment,
            internal_moment=internal_moment,

            external_shear=external_shear,
            internal_shear=internal_shear,

            external_bar_diameter=25.0,
            external_spacing=225.0,

            internal_bar_diameter=20.0,
            internal_spacing=225.0,
        )

        results.stem_design.extend(
            [
                CalculationCheck(
                    name="Stem external design moment",
                    value=stem_design.external.design_moment,
                    unit="kNm/m",
                    governing=True,
                ),

                CalculationCheck(
                    name="Stem external shear",
                    value=stem_design.external.shear_demand,
                    unit="kN/m",
                ),

                CalculationCheck(
                    name="Stem external minimum steel",
                    value=stem_design.external.minimum_steel,
                    unit="mm2/m",
                ),

                CalculationCheck(
                    name="Stem external provided steel",
                    value=stem_design.external.provided_steel,
                    unit="mm2/m",
                    limit=stem_design.external.minimum_steel,
                    status=_status_from_bool(
                        stem_design.external.reinforcement_ok
                    ),
                ),

                CalculationCheck(
                    name="Stem external moment resistance",
                    value=stem_design.external.moment_resistance,
                    unit="kNm/m",
                    limit=stem_design.external.design_moment,
                    status=_status_from_bool(
                        stem_design.external.moment_ok
                    ),
                ),

                CalculationCheck(
                    name="Stem external shear capacity",
                    value=stem_design.external.shear_capacity,
                    unit="kN/m",
                    limit=stem_design.external.shear_demand,
                    status=_status_from_bool(
                        stem_design.external.shear_ok
                    ),
                ),
            ]
        )


    # ---------------------------------------------------------
    # OVERALL STATUS
    # ---------------------------------------------------------

    has_failure = any(
        check.status == CheckStatus.FAIL
        for category in (
            results.geometry,
            results.earth_pressure,
            results.loads,
            results.weights,
            results.stability,
            results.support_reactions,
            results.wall_actions,
            results.slenderness,
            results.stem_design,
            results.heel_design,
            results.toe_design,
            results.shear_key_design,
            results.crack_width,
        )
        for check in category
    )


    results.overall_status = (
        CheckStatus.FAIL
        if has_failure
        else CheckStatus.PASS
    )

    return results
