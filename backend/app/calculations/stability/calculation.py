# calculation.py

from __future__ import annotations

from math import pi, radians, sqrt, tan

from backend.app.calculations.earth_pressure import (
    active_earth_pressure_coefficient,
    calculate_legacy_lateral_components,
    total_lateral_force,
    total_lateral_moment,
)
from backend.app.models.materials import MaterialProperties
from backend.app.models.soil import SoilProperties
from backend.app.models.wall import WallGeometry

from .result import StabilityResult


def _legacy_elastic_wall_actions(
    *,
    wall_height: float,
    retained_height: float,
    top_thickness: float,
    base_thickness: float,
    soil_unit_weight: float,
    submerged_unit_weight: float,
    friction_angle: float,
    cohesion: float,
    surcharge_dead: float,
    surcharge_live: float,
    line_load_dead: float,
    line_load_live: float,
    line_load_distance: float,
    groundwater_elevation: float,
) -> tuple[float, float, float]:

    H = wall_height
    HE = retained_height
    Tb = base_thickness
    TW = top_thickness
    hw = groundwater_elevation
    q = soil_unit_weight
    qs = submerged_unit_weight

    ka = active_earth_pressure_coefficient(
        friction_angle
    )

    kac = 2.0 * sqrt(ka)
    c = cohesion

    L = H - Tb / 2.0

    if L <= 0:
        return 0.0, 0.0, 0.0

    h_e = max(
        HE - Tb / 2.0,
        0.0,
    )

    # ---------------------------------------------------------
    # RCC61 C26 : EARTH PRESSURE
    # ---------------------------------------------------------

    if h_e <= 0:
        pe_force = 0.0
        pe_arm = 0.0

    else:

        hw_offset = hw - Tb / 2.0

        if hw_offset == 0:
            pe_raw = (
                (
                    h_e * q * ka
                    - c * kac
                )
                * h_e
                / 2.0
            )

        else:
            pe_raw = (
                (
                    h_e * q * ka
                    - c * kac
                )
                * h_e
                / 2.0
                -
                hw_offset
                * (q - qs)
                * ka
                * hw_offset
                / 2.0
            )

        pe_minimum = (
            q / 4.0
            * h_e**2
            / 2.0
        )

        pe_force = max(
            pe_raw,
            pe_minimum,
        )

        if hw > Tb / 2.0:
            pe_arm = h_e / 3.0
        else:
            pe_arm = h_e / 3.0

    # ---------------------------------------------------------
    # RCC61 C27:C31
    # ---------------------------------------------------------

    ps_gk = (
        surcharge_dead
        * ka
        * h_e
    )

    ps_qk = (
        surcharge_live
        * ka
        * h_e
    )

    pl_gk = (
        line_load_dead
        * ka
    )

    pl_qk = (
        line_load_live
        * ka
    )

    pw = (
        10.0
        * hw**2
        / 2.0
    )

    # ---------------------------------------------------------
    # RCC61 M23:M28 / N23:N28
    # ---------------------------------------------------------

    m23 = max(
        h_e,
        0.0,
    )

    n23 = L - m23

    m24 = max(
        h_e,
        0.0,
    )

    n24 = L - m24

    m25 = max(
        h_e,
        0.0,
    )

    n25 = L - m25

    line_height = max(
        h_e
        - line_load_distance
        * tan(radians(40.0)),
        0.0,
    )

    m26 = line_height
    n26 = L - m26

    m27 = line_height
    n27 = L - m27

    m28 = max(
        hw - Tb / 2.0,
        0.0,
    )

    n28 = L - m28

    # ---------------------------------------------------------
    # RCC61 H26
    # ---------------------------------------------------------

    if (
        h_e > 0
        and L > 0
    ):

        if (
            (
                (
                    h_e
                    * q
                    * ka
                    - c * kac
                )
                * h_e
                / 2.0
            )
            <
            (
                0.25
                * q
                * m23**2
                / 2.0
            )
        ):

            h26 = (
                q
                * m23**2
                / (
                    20.0
                    * L**3
                )
                * (
                    5.0 * L
                    - m23
                )
            )

        else:

            h26 = (
                (
                    (
                        (
                            h_e
                            * q
                            * ka
                            - c * kac
                        )
                        * h_e
                        / 2.0
                    )
                    * m23**2
                    / (
                        20.0
                        * L**3
                    )
                    * (
                        5.0 * L
                        - m23
                    )
                )
            )

    else:
        h26 = 0.0

    # ---------------------------------------------------------
    # RCC61 H27:H31
    # ---------------------------------------------------------

    p24 = (
        m24 / L
        if L
        else 0.0
    )

    p25 = (
        m25 / L
        if L
        else 0.0
    )

    h27 = (
        ps_gk
        * p24**2
        / 8.0
        * (4.0 - p24)
        if m24
        else 0.0
    )

    h28 = (
        ps_qk
        * p25**2
        / 8.0
        * (4.0 - p25)
        if m25
        else 0.0
    )

    h29 = (
        pl_gk
        * m26**2
        * (n26 + 2.0 * L)
        / (
            2.0
            * L**3
        )
        if L
        else 0.0
    )

    h30 = (
        pl_qk
        * m27**2
        * (n27 + 2.0 * L)
        / (
            2.0
            * L**3
        )
        if L
        else 0.0
    )

    h31 = (
        pw
        * m28**2
        / (
            20.0
            * L**3
        )
        * (
            5.0 * L
            - m28
        )
        if L
        else 0.0
    )

    # ---------------------------------------------------------
    # RCC61 G26:G31
    # ---------------------------------------------------------

    g26 = pe_force - h26

    g27 = (
        ps_gk
        / 8.0
        * (
            8.0
            - p24**2
            * (4.0 - p24)
        )
    )

    g28 = (
        ps_qk
        / 8.0
        * (
            8.0
            - p25**2
            * (4.0 - p25)
        )
    )

    g29 = pl_gk - h29
    g30 = pl_qk - h30
    g31 = pw - h31

    base_reaction = (
        g26
        + g27
        + g28
        + g29
        + g30
        + g31
    )

    # ---------------------------------------------------------
    # RCC61 E26:E31
    # ---------------------------------------------------------

    e26 = -(
        pe_force
        * pe_arm
        - h26 * L
    )

    e27 = -(
        ps_gk
        * m24
        / 8.0
        * (2.0 - p24)**2
    )

    e28 = -(
        ps_qk
        * m25
        / 8.0
        * (2.0 - p25)**2
    )

    e29 = (
        -pl_gk
        * n26
        * (
            L**2
            - n26**2
        )
        / (
            2.0
            * L**2
        )
    )

    e30 = (
        -pl_qk
        * n27
        * (
            L**2
            - n27**2
        )
        / (
            2.0
            * L**2
        )
    )

    e31 = -(
        pw
        * (
            m28 / 3.0
            if m28
            else 0.0
        )
        - h31 * L
    )

    mo = (
        e26
        + e27
        + e28
        + e29
        + e30
        + e31
    )

    # RCC61 G48:
    # MO - live surcharge moment - live line-load moment
    stability_moment = (
        mo
        - e28
        - e30
    )

    return (
        stability_moment,
        base_reaction,
        base_reaction,
    )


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

    B = wall.base_width
    TW = wall.top_thickness
    Tb = wall.base_thickness

    BI = (
        B
        - wall.toe_length
        - wall.heel_length
    )

    if BI < 0:
        raise ValueError(
            "Toe length plus heel length cannot exceed base width"
        )

    HE = wall.height

    H = B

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

    wall_load = (
        wall_load_dead
        + wall_load_live
    )

    wall_self_weight = (
        TW
        * (H - Tb)
        * materials.concrete_density
    )

    base_weight = (
        Tb
        * B
        * materials.concrete_density
    )

    if groundwater_depth < Tb:

        earth_weight = (
            (HE - Tb)
            * soil.unit_weight
            * BI
        )

        water_weight = 0.0

    else:

        earth_weight = (
            (
                (HE - groundwater_depth)
                * soil.unit_weight
                +
                (
                    groundwater_depth - Tb
                )
                * submerged_unit_weight
            )
            * BI
        )

        water_weight = (
            (
                groundwater_depth - Tb
            )
            * BI
            * 10.0
        )

    surcharge_weight = (
        surcharge_dead
        * BI
    )

    line_load_weight = line_load_dead

    vertical_force = (
        wall_load
        + wall_self_weight
        + base_weight
        + earth_weight
        + water_weight
        + surcharge_weight
        + line_load_weight
    )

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

    if (
        BI
        - line_load_distance
    ) < 0:

        line_arm = 0.0

    else:

        line_arm = (
            B / 2.0
            - (
                BI
                - line_load_distance
            )
        )

    vertical_moment = (
        wall_load * wall_arm
        + wall_self_weight * wall_arm
        + base_weight * base_arm
        + earth_weight * earth_arm
        + water_weight * water_arm
        + surcharge_weight * surcharge_arm
        + line_load_weight * line_arm
    )

    lateral_components = (
        calculate_legacy_lateral_components(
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
    )

    lateral_force = total_lateral_force(
        lateral_components
    )

    lateral_moment = total_lateral_moment(
        lateral_components
    )

    (
        legacy_stability_moment,
        legacy_base_reaction,
        _,
    ) = _legacy_elastic_wall_actions(
        wall_height=H,
        retained_height=HE,
        top_thickness=TW,
        base_thickness=Tb,
        soil_unit_weight=soil.unit_weight,
        submerged_unit_weight=submerged_unit_weight,
        friction_angle=soil.friction_angle,
        cohesion=soil.cohesion,
        surcharge_dead=surcharge_dead,
        surcharge_live=surcharge_live,
        line_load_dead=line_load_dead,
        line_load_live=line_load_live,
        line_load_distance=line_load_distance,
        groundwater_elevation=groundwater_depth,
    )

    resultant_moment = (
        vertical_moment
        - lateral_moment
    )

    if vertical_force == 0.0:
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
            vertical_force
            / B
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

    phi_base = (
        base_friction_angle
        if base_friction_angle is not None
        else 20.0
    )

    base_friction = -(
        vertical_force
        * tan(
            phi_base
            * pi
            / 180.0
        )
        + B
        * base_cohesion
    )

    sliding_resistance = abs(
        base_friction
    )

    stability_lateral_force = (
        legacy_base_reaction
    )

    if stability_lateral_force <= 0:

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