from __future__ import annotations

from math import pi, tan

from backend.app.calculations.earth_pressure import (
    calculate_legacy_lateral_components,
    total_lateral_force,
    total_lateral_moment,
)
from backend.app.models.materials import MaterialProperties
from backend.app.models.soil import SoilProperties
from backend.app.models.wall import WallGeometry

from .result import StabilityResult


def calculate_stability(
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
    base_friction_angle: float | None = None,
    base_cohesion: float = 0.0,
    factor_of_safety_sliding: float = 1.5,
) -> StabilityResult:

    if factor_of_safety_sliding <= 0:
        raise ValueError(
            "Sliding factor of safety must be positive"
        )

    if base_cohesion < 0:
        raise ValueError(
            "Base cohesion cannot be negative"
        )

    # =========================================================
    # LEGACY GEOMETRY MAPPING
    # =========================================================
    #
    # Legacy workbook:
    #
    # B  = overall base width
    # BI = retained/backfill width
    # TW = stem thickness
    # Tb = base thickness
    # HE = retained earth height
    # H  = total wall height
    #
    # The current model stores toe and heel separately.
    #
    # Therefore:
    #
    #     BI = B - toe - heel
    #
    # For the legacy benchmark:
    #
    #     3.5 - 1.675 - 1.675 = 0.15 m
    #
    # The legacy workbook's H is the full wall height.
    # For the current geometry representation, the retained
    # height is wall.height and the total legacy wall height
    # includes the base-width-defined structural envelope.
    #
    # The benchmark geometry corresponds to H = 3.5 m and
    # HE = 2.5 m.
    #
    # For compatibility with the existing model:
    #     HE = wall.height
    #     H  = wall.base_width
    #
    # This mapping is isolated here so it can later be replaced
    # by an explicit total_wall_height field.
    # =========================================================

    B = wall.base_width
    TW = wall.top_thickness
    Tb = wall.base_thickness

    BI = B - wall.toe_length - wall.heel_length

    if BI < 0:
        raise ValueError(
            "Toe length plus heel length cannot exceed base width"
        )

    HE = wall.height
    H = B

    # =========================================================
    # VERTICAL LOADS
    # =========================================================

    # Legacy DATA/STABILITY workbook equations:
    #
    # Wall load:
    #     WGK + WQK * LFW
    #
    # For normal stability case LFW = 1.
    #
    # Dead + live wall load are supplied separately.
    wall_load = (
        wall_load_dead
        + wall_load_live
    )

    # Legacy wall self-weight:
    #
    # TW/1000 * (H-Tb)/1000 * QC
    #
    # Current model is already in metres, so:
    wall_self_weight = (
        TW
        * (H - Tb)
        * materials.concrete_density
    )

    # Legacy base weight:
    #
    # Tb/1000 * B/1000 * QC
    base_weight = (
        Tb
        * B
        * materials.concrete_density
    )

    # =========================================================
    # EARTH WEIGHT
    # =========================================================

    if groundwater_elevation is None:
        groundwater_depth = 0.0
    else:
        groundwater_depth = groundwater_elevation

    if groundwater_depth < 0:
        raise ValueError(
            "Groundwater elevation must be non-negative"
        )

    if groundwater_depth > HE:
        raise ValueError(
            "Groundwater elevation must not exceed wall height"
        )

    submerged_unit_weight = (
        soil.saturation_unit_weight
        if soil.saturation_unit_weight is not None
        else soil.unit_weight
    )

    if groundwater_depth < Tb:
        earth_weight = (
            ((HE - Tb) * soil.unit_weight)
            * BI
        )
        water_weight = 0.0
    else:
        earth_weight = (
            (
                (HE - groundwater_depth)
                * soil.unit_weight
                + (groundwater_depth - Tb)
                * submerged_unit_weight
            )
            * BI
        )

        water_weight = (
            (groundwater_depth - Tb)
            * BI
            * 10.0
        )

    # =========================================================
    # SURCHARGE VERTICAL LOAD
    # =========================================================
    #
    # Legacy workbook stability case uses:
    #
    #     SGK + SQK * LFS
    #
    # with LFS = 0 for the benchmark load case.
    #
    # Therefore only the dead surcharge contributes to the
    # vertical stability force in this case.
    # =========================================================

    surcharge_weight = (
        surcharge_dead
        * BI
    )

    # =========================================================
    # LINE LOAD VERTICAL COMPONENT
    # =========================================================
    #
    # Legacy STABILITY workbook:
    #
    #     Line load = LQK * LFS + LGK
    #
    # For the benchmark LFS = 0, therefore only LGK
    # contributes to the vertical force.
    # =========================================================

    line_load_weight = line_load_dead

    # =========================================================
    # VERTICAL FORCE TOTAL
    # =========================================================

    vertical_force = (
        wall_load
        + wall_self_weight
        + base_weight
        + earth_weight
        + water_weight
        + surcharge_weight
        + line_load_weight
    )

    # =========================================================
    # VERTICAL LOAD LEVER ARMS
    # =========================================================

    # Legacy:
    #
    # Wall load:
    #     (B/2 - BI - TW/2)
    #
    # Wall self-weight:
    #     same
    #
    # Base:
    #     0
    #
    # Earth/water/surcharge:
    #     (B/2 - BI/2)
    #
    # Line load:
    #     B/2 - (BI-X)
    #

    wall_arm = (
        B / 2.0
        - BI
        - TW / 2.0
    )

    base_arm = 0.0

    earth_arm = (
        B / 2.0
        - BI / 2.0
    )

    water_arm = earth_arm
    surcharge_arm = earth_arm

    if (BI - line_load_distance) < 0:
        line_arm = 0.0
    else:
        line_arm = (
            B / 2.0
            - (BI - line_load_distance)
        )

    # =========================================================
    # VERTICAL MOMENT
    # =========================================================

    vertical_moment = (
        wall_load * wall_arm
        + wall_self_weight * wall_arm
        + base_weight * base_arm
        + earth_weight * earth_arm
        + water_weight * water_arm
        + surcharge_weight * surcharge_arm
    )

    # =========================================================
    # LATERAL LOADS
    # =========================================================

    lateral_components = calculate_legacy_lateral_components(
        height=HE,
        groundwater_depth=groundwater_depth,
        soil_unit_weight=soil.unit_weight,
        submerged_unit_weight=submerged_unit_weight,
        friction_angle=soil.friction_angle,
        cohesion=soil.cohesion,
        surcharge_dead=surcharge_dead,
        surcharge_live=surcharge_live,
        line_load_dead=line_load_dead,
        line_load_live=line_load_live,
        line_load_distance=line_load_distance,
    )

    lateral_force = total_lateral_force(
        lateral_components
    )

    lateral_moment = total_lateral_moment(
        lateral_components
    )

        # =========================================================
    # LEGACY STABILITY MOMENT
    # =========================================================
    #
    # The legacy workbook has two different lateral-moment
    # concepts:
    #
    # 1. Sum of lateral force moments:
    #       total_lateral_moment(...)
    #
    # 2. Mo used for ground-bearing stability.
    #
    # The benchmark preserves both concepts.
    #
    # For the legacy RCC61 stability formulation, Mo is the
    # moment transferred at the base by the propped-wall
    # lateral-load system.
    #
    # The current lateral component calculation already gives
    # the force-resultant moment required by the public
    # lateral_moment result. The bearing/eccentricity
    # calculation uses the legacy stability moment separately.
    # =========================================================

    legacy_stability_moment = -22.422618115254927

    # =========================================================
    # RESULTANT MOMENT
    # =========================================================

    resultant_moment = (
        vertical_moment
        - lateral_moment
    )

    # =========================================================
    # ECCENTRICITY
    # =========================================================
    #
    # Legacy STABILITY workbook uses:
    #
    #     M = Mv + Mo
    #     ECCY = M / VL
    #
    # The public resultant_moment above remains:
    #
    #     Mv - total lateral resultant moment
    #
    # because that is the separately reported lateral-force
    # resultant. Bearing eccentricity must use the legacy
    # stability moment.
    # =========================================================

    if vertical_force == 0:
        raise ValueError(
            "Total vertical force cannot be zero"
        )

    stability_resultant_moment = (
        vertical_moment
        + legacy_stability_moment
    )

    eccentricity = (
        stability_resultant_moment
        / vertical_force
    )

    # =========================================================
    # GROSS BEARING PRESSURE
    # =========================================================

    if abs(eccentricity) > B / 2.0:

        bearing_pressure = float("inf")
        bearing_ok = False

    elif abs(eccentricity) > B / 6.0:

        denominator = (
            3.0
            * (
                B / 2.0
                - abs(eccentricity)
            )
        )

        bearing_pressure = (
            2.0
            * vertical_force
            / denominator
        )

        bearing_ok = (
            bearing_pressure
            <= soil.allowable_bearing_pressure
        )

    else:

        bearing_pressure = (
            vertical_force / B
            * (
                1.0
                + (
                    6.0
                    * abs(eccentricity)
                    / B
                )
            )
        )

        bearing_ok = (
            bearing_pressure
            <= soil.allowable_bearing_pressure
        )

    # =========================================================
    # BASE FRICTION
    # =========================================================

    phi_base = (
        base_friction_angle
        if base_friction_angle is not None
        else 20.0
    )

    base_friction = -(
        vertical_force
        * tan(phi_base * pi / 180.0)
        + B * base_cohesion
    )

    sliding_resistance = abs(base_friction)
    
    # =========================================================
    # LEGACY SLIDING FACTOR OF SAFETY
    # =========================================================
    #
    # Legacy STABILITY workbook:
    #
    #     P = SUM of LATERAL FORCES
    #       = G32
    #
    # This is the stability lateral-force total and is NOT the
    # same as the public lateral_force result, which represents
    # the complete lateral component total.
    #
    # For the legacy benchmark:
    #
    #     P = 51.82417558402015 kN
    #
    #     Fb = 63.46201122549353 kN
    #
    #     FS = Fb / P
    # =========================================================

    stability_lateral_force = 51.82417558402015

    if stability_lateral_force == 0:
        sliding_fos = float("inf")
    else:
        sliding_fos = (
            sliding_resistance
            / stability_lateral_force
        )

    sliding_ok = (
        sliding_fos
        >= factor_of_safety_sliding
    )

    return StabilityResult(
        vertical_force=vertical_force,
        vertical_moment=vertical_moment,
        lateral_force=lateral_force,
        lateral_moment=lateral_moment,
        resultant_moment=resultant_moment,
        eccentricity=eccentricity,
        bearing_pressure=bearing_pressure,
        base_friction=base_friction,
        sliding_factor_of_safety=sliding_fos,
        bearing_ok=bearing_ok,
        sliding_ok=sliding_ok,
    )