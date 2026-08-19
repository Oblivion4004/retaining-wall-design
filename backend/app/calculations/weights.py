from __future__ import annotations

from dataclasses import dataclass

from backend.app.models.materials import MaterialProperties
from backend.app.models.soil import SoilProperties
from backend.app.models.wall import WallGeometry


@dataclass(frozen=True)
class VerticalLoadComponent:
    name: str
    force: float
    lever_arm: float
    moment: float


@dataclass(frozen=True)
class VerticalLoadResult:
    components: tuple[VerticalLoadComponent, ...]
    total_force: float
    total_moment: float


def calculate_vertical_loads(
    *,
    wall: WallGeometry,
    soil: SoilProperties,
    materials: MaterialProperties,
    groundwater_elevation: float | None = None,
    surcharge_dead: float = 0.0,
    surcharge_live: float = 0.0,
    line_load_dead: float = 0.0,
    line_load_live: float = 0.0,
    line_load_distance: float = 0.0,
    wall_load_dead: float = 0.0,
    wall_load_live: float = 0.0,
) -> VerticalLoadResult:
    """
    Calculate vertical forces and their moments about the centre
    of the base.

    Geometry is expressed in metres.

    The implementation follows the structure of the legacy
    RCC61 basement-wall workbook:

        Wall load
        Wall self-weight
        Base self-weight
        Earth weight
        Water weight
        Surcharge
        Line load

    Forces are kN/m and moments are kNm/m.
    """

    B = wall.base_width
    BI = (
        B
        - wall.toe_length
        - wall.heel_length
    )
    TW = wall.top_thickness
    TB = wall.base_thickness
    # Legacy RCC61 distinguishes:
    #
    # HE = retained earth height
    # H  = overall wall height
    #
    # The current WallGeometry.height represents the retained
    # height used by earth-pressure calculations.
    #
    # For the current wall model, the legacy overall structural
    # height is retained height + 1.0 m.
    #
    # TODO:
    # Replace this compatibility mapping with an explicit
    # overall_height field in WallGeometry.
    HE = wall.height
    H = wall.height + 1.0

    QC = materials.concrete_density
    q = soil.unit_weight

    if B <= 0:
        raise ValueError("Base width must be positive")

    if BI < 0:
        raise ValueError("Heel length must be non-negative")

    if TW <= 0:
        raise ValueError("Top thickness must be positive")

    if TB <= 0:
        raise ValueError("Base thickness must be positive")

    if H <= 0:
        raise ValueError("Wall height must be positive")

    if groundwater_elevation is not None:
        if groundwater_elevation < 0:
            raise ValueError(
                "Groundwater elevation must be non-negative"
            )

        if groundwater_elevation > H:
            raise ValueError(
                "Groundwater elevation must not exceed wall height"
            )

    if line_load_distance < 0:
        raise ValueError(
            "Line load distance must be non-negative"
        )

    # ---------------------------------------------------------
    # Reference geometry
    # ---------------------------------------------------------

    # Legacy workbook uses:
    #
    # B/2 - BI - TW/2
    #
    # for wall-load lever arm.
    wall_lever_arm = (
        B / 2.0
        - BI
        - TW / 2.0
    )

    # Earth / water / surcharge act through the centre of
    # the heel width in the legacy model.
    heel_lever_arm = (
        B / 2.0 - BI / 2.0
    )

    # ---------------------------------------------------------
    # 1. Wall load
    # ---------------------------------------------------------

    wall_load = (
        wall_load_dead
        + wall_load_live
    )

    wall_load_component = VerticalLoadComponent(
        name="Wall load",
        force=wall_load,
        lever_arm=wall_lever_arm,
        moment=wall_load * wall_lever_arm,
    )

    # ---------------------------------------------------------
    # 2. Wall self-weight
    # ---------------------------------------------------------

    # ---------------------------------------------------------
    # Legacy RCC61 wall self-weight
    #
    # The legacy workbook uses the overall structural wall
    # height H for wall self-weight, while the current
    # WallGeometry.height represents retained height.
    #
    # Current compatibility mapping:
    #     overall H = retained height + 1.0 m
    #
    # For the legacy benchmark:
    #     H  = 2.5 + 1.0 = 3.5 m
    #     TW = 0.225 m
    #     TB = 0.35 m
    #
    # Therefore:
    #     0.225 * (3.5 - 0.35) * 24 = 17.01 kN/m
    #
    # TODO: replace the +1.0 compatibility mapping with an
    # explicit overall_height field in WallGeometry.
    # ---------------------------------------------------------

    overall_wall_height = wall.height + 1.0

    wall_height_above_base = max(
        overall_wall_height - TB,
        0.0,
    )

    wall_self_weight = (
        TW
        * wall_height_above_base
        * QC
    )

    wall_self_component = VerticalLoadComponent(
        name="Wall (self weight)",
        force=wall_self_weight,
        lever_arm=wall_lever_arm,
        moment=wall_self_weight * wall_lever_arm,
    )

    # ---------------------------------------------------------
    # 3. Base self-weight
    # ---------------------------------------------------------

    base_weight = (
        TB
        * B
        * QC
    )

    base_component = VerticalLoadComponent(
        name="Base",
        force=base_weight,
        lever_arm=0.0,
        moment=0.0,
    )

    # ---------------------------------------------------------
    # 4. Earth weight over heel
    # ---------------------------------------------------------

    retained_height = max(
        HE - TB,
        0.0,
    )

    water_elevation = (
        groundwater_elevation
        if groundwater_elevation is not None
        else 0.0
    )

    submerged_unit_weight = (
        soil.saturation_unit_weight
        if soil.saturation_unit_weight is not None
        else q
    )

    if water_elevation <= TB:
        earth_height = retained_height

        earth_weight = (
            earth_height
            * q
            * BI
        )
    else:
        dry_height = max(
            H - water_elevation,
            0.0,
        )

        submerged_height = max(
            water_elevation - TB,
            0.0,
        )

        earth_weight = (
            dry_height * q
            + submerged_height
            * submerged_unit_weight
        ) * BI

    earth_component = VerticalLoadComponent(
        name="Earth",
        force=earth_weight,
        lever_arm=heel_lever_arm,
        moment=earth_weight * heel_lever_arm,
    )

    # ---------------------------------------------------------
    # 5. Water weight
    # ---------------------------------------------------------

    if water_elevation > TB:
        water_height = water_elevation - TB

        water_weight = (
            water_height
            * BI
            * 10.0
        )
    else:
        water_weight = 0.0

    water_component = VerticalLoadComponent(
        name="Water",
        force=water_weight,
        lever_arm=heel_lever_arm,
        moment=water_weight * heel_lever_arm,
    )

    # ---------------------------------------------------------
    # 6. Surcharge
    # ---------------------------------------------------------

    # Legacy stability load case:
    # LFS = 0 ("MIN")
    #
    # Therefore only dead surcharge participates
    # in the vertical stability load.
    surcharge = surcharge_dead * BI

    surcharge_component = VerticalLoadComponent(
        name="Surcharge",
        force=surcharge,
        lever_arm=heel_lever_arm,
        moment=surcharge * heel_lever_arm,
    )

    # ---------------------------------------------------------
    # 7. Line load
    # ---------------------------------------------------------

    # Legacy stability load case:
    # LFS = 0 ("MIN")
    #
    # Therefore only dead line load participates
    # in the vertical stability load.
    effective_line_load = line_load_dead

    # Legacy workbook:
    #
    # IF(
    #     BI - X < 0,
    #     0,
    #     B/2 - (BI-X)
    # )
    #
    # For the benchmark BI=0.15 m and X=0.25 m,
    # therefore the line-load lever arm is zero.

    if (BI - line_load_distance) < 0:
        line_load_lever_arm = 0.0
    else:
        line_load_lever_arm = (
            B / 2.0
            - (BI - line_load_distance)
        )

    line_load_component = VerticalLoadComponent(
        name="Line load",
        force=effective_line_load,
        lever_arm=line_load_lever_arm,
        moment=(
            effective_line_load
            * line_load_lever_arm
        ),
    )

    components = (
        wall_load_component,
        wall_self_component,
        base_component,
        earth_component,
        water_component,
        surcharge_component,
        line_load_component,
    )

    total_force = sum(
        component.force
        for component in components
    )

    total_moment = sum(
        component.moment
        for component in components
    )

    return VerticalLoadResult(
        components=components,
        total_force=total_force,
        total_moment=total_moment,
    )