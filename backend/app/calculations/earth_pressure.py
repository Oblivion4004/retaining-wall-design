from __future__ import annotations

from dataclasses import dataclass
from math import radians, sin, sqrt, tan

from pydantic import BaseModel, ConfigDict, Field

from backend.app.models.soil import SoilProperties


class EarthPressurePoint(BaseModel):
    model_config = ConfigDict(extra="forbid")

    elevation: float = Field(..., ge=0)
    pressure: float = Field(..., ge=0)


class EarthPressureResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    coefficient: float = Field(..., ge=0)

    pressure_distribution: list[EarthPressurePoint] = Field(
        default_factory=list
    )

    resultant_force: float = Field(..., ge=0)

    resultant_elevation: float = Field(..., ge=0)

    moment_about_base: float = Field(..., ge=0)


@dataclass(frozen=True)
class LateralLoadComponent:
    name: str
    force: float
    lever_arm: float
    factor: float

    @property
    def moment(self) -> float:
        return self.force * self.lever_arm


def active_earth_pressure_coefficient(
    friction_angle: float,
) -> float:
    """
    Legacy workbook earth-pressure coefficient.

    The extracted workbook uses:

        Ka = 1 - sin(phi)

    This is intentionally retained as the legacy calculation basis.
    It is NOT the classical Rankine active coefficient.
    """

    if friction_angle <= 0 or friction_angle >= 90:
        raise ValueError(
            "Friction angle must be greater than 0 and less than 90 degrees"
        )

    return 1.0 - sin(radians(friction_angle))


def calculate_earth_pressure(
    *,
    height: float,
    soil: SoilProperties,
) -> EarthPressureResult:
    """
    Calculate the basic lateral earth-pressure distribution using
    the legacy workbook coefficient basis.

    Legacy workbook basis:

        Ka = 1 - sin(phi)

        p(z) = Ka * gamma * z

        P = Ka * gamma * H² / 2

        lever arm = H / 3

        M = P * H / 3

    Elevation is measured upward from the base.
    """

    if height <= 0:
        raise ValueError("Wall height must be positive")

    ka = active_earth_pressure_coefficient(
        soil.friction_angle
    )

    number_of_points = 20

    pressure_distribution = [
        EarthPressurePoint(
            elevation=height * i / number_of_points,
            pressure=(
                ka
                * soil.unit_weight
                * (height * i / number_of_points)
            ),
        )
        for i in range(number_of_points + 1)
    ]

    resultant_force = (
        ka
        * soil.unit_weight
        * height**2
        / 2.0
    )

    resultant_elevation = height / 3.0

    moment_about_base = (
        resultant_force
        * resultant_elevation
    )

    return EarthPressureResult(
        coefficient=ka,
        pressure_distribution=pressure_distribution,
        resultant_force=resultant_force,
        resultant_elevation=resultant_elevation,
        moment_about_base=moment_about_base,
    )


def calculate_legacy_lateral_components(
    *,
    height: float,
    groundwater_depth: float,
    soil_unit_weight: float,
    submerged_unit_weight: float,
    friction_angle: float,
    cohesion: float,
    surcharge_dead: float,
    surcharge_live: float,
    line_load_dead: float,
    line_load_live: float,
    line_load_distance: float,
) -> list[LateralLoadComponent]:
    """
    Reproduce the lateral-load component calculations extracted
    from the legacy RCC basement-wall workbook.

    Components:

        PE
        PS(GK)
        PS(QK)
        PL(GK)
        PL(QK)
        PW

    Units:

        height                  -> m
        groundwater_depth       -> m
        unit weights            -> kN/m³
        surcharge               -> kN/m²
        line loads              -> kN/m
        line load distance      -> m

    Resulting forces are kN per metre run of wall.
    """

    if height <= 0:
        raise ValueError("Wall height must be positive")

    if groundwater_depth < 0:
        raise ValueError(
            "Groundwater depth must be non-negative"
        )

    if groundwater_depth > height:
        raise ValueError(
            "Groundwater depth must not exceed wall height"
        )

    if soil_unit_weight <= 0:
        raise ValueError(
            "Soil unit weight must be positive"
        )

    if submerged_unit_weight <= 0:
        raise ValueError(
            "Submerged unit weight must be positive"
        )

    if line_load_distance < 0:
        raise ValueError(
            "Line load distance must be non-negative"
        )

    ka = active_earth_pressure_coefficient(
        friction_angle
    )

    kac = 2.0 * sqrt(ka)

    h = height
    hw = groundwater_depth
    q = soil_unit_weight
    qs = submerged_unit_weight
    c = cohesion

    # ------------------------------------------------------------
    # PE
    #
    # Workbook:
    #
    # IF(Hw=0,
    #   ((H*q*Ka)-C*Kac)*H/2,
    #   (H*q*Ka-C*Kac)*H/2
    #       - Hw*(q-QS)*Ka*Hw/2
    # )
    #
    # with the minimum pressure condition:
    #
    # q/4 * H² / 2
    # ------------------------------------------------------------

    if hw == 0:
        pe_raw = (
            (h * q * ka - c * kac)
            * h
            / 2.0
        )
    else:
        pe_raw = (
            (h * q * ka - c * kac)
            * h
            / 2.0
            - hw
            * (q - qs)
            * ka
            * hw
            / 2.0
        )

    minimum_pe = (
        q / 4.0
        * h**2
        / 2.0
    )

    pe_force = max(
        pe_raw,
        minimum_pe,
    )

    # ------------------------------------------------------------
    # PE lever arm
    #
    # For the normal no-water case:
    #
    # H / 3
    #
    # The legacy workbook returns H/3 for the supplied example.
    # ------------------------------------------------------------

    if hw == 0:
        pe_lever_arm = h / 3.0
    else:
        denominator = (
            ka * q * h**2 / 2.0
            - ka * (q - qs) * hw**2 / 2.0
            - c * kac * h
        )

        if denominator <= 0:
            pe_lever_arm = h / 3.0
        else:
            numerator = (
                (
                    ka
                    * q
                    * (h - hw) ** 2
                    / 2.0
                )
                * (
                    hw
                    + (h - hw) / 3.0
                )
                + (
                    ka
                    * q
                    * (h - hw)
                    * hw
                    * hw
                    / 2.0
                )
                + (
                    ka
                    * (qs)
                    * hw**2
                    / 2.0
                    * hw
                    / 3.0
                    - c
                    * kac
                    * h
                    * h
                    / 2.0
                )
            )

            pe_lever_arm = (
                numerator / pe_force
            )

    # ------------------------------------------------------------
    # PS(GK)
    #
    # = SGK * Ka * H
    # lever = H / 2
    # ------------------------------------------------------------

    ps_gk_force = (
        surcharge_dead
        * ka
        * h
    )

    ps_gk_lever = h / 2.0

    # ------------------------------------------------------------
    # PS(QK)
    #
    # = SQK * Ka * H
    # lever = H / 2
    # ------------------------------------------------------------

    ps_qk_force = (
        surcharge_live
        * ka
        * h
    )

    ps_qk_lever = h / 2.0

    # ------------------------------------------------------------
    # PL(GK)
    #
    # = LGK * Ka
    #
    # Lever:
    #
    # (H - X*tan(40°)) / 1000
    #
    # after converting the legacy workbook's X from mm to m.
    # ------------------------------------------------------------

    line_load_height = (
        h
        - line_load_distance
        * tan(radians(40.0))
    )

    pl_lever = max(
        line_load_height,
        0.0,
    )

    pl_gk_force = (
        line_load_dead
        * ka
    )

    # ------------------------------------------------------------
    # PL(QK)
    # ------------------------------------------------------------

    pl_qk_force = (
        line_load_live
        * ka
    )

    # ------------------------------------------------------------
    # PW
    #
    # = 10 * Hw² / 2
    #
    # resultant at Hw/3
    # ------------------------------------------------------------

    water_unit_weight = 10.0

    pw_force = (
        water_unit_weight
        * hw**2
        / 2.0
    )

    pw_lever = (
        hw / 3.0
        if hw > 0
        else 0.0
    )

    return [
        LateralLoadComponent(
            name="PE",
            force=pe_force,
            lever_arm=pe_lever_arm,
            factor=1.4,
        ),
        LateralLoadComponent(
            name="PS(GK)",
            force=ps_gk_force,
            lever_arm=ps_gk_lever,
            factor=1.4,
        ),
        LateralLoadComponent(
            name="PS(QK)",
            force=ps_qk_force,
            lever_arm=ps_qk_lever,
            factor=1.6,
        ),
        LateralLoadComponent(
            name="PL(GK)",
            force=pl_gk_force,
            lever_arm=pl_lever,
            factor=1.4,
        ),
        LateralLoadComponent(
            name="PL(QK)",
            force=pl_qk_force,
            lever_arm=pl_lever,
            factor=1.6,
        ),
        LateralLoadComponent(
            name="PW",
            force=pw_force,
            lever_arm=pw_lever,
            factor=1.4,
        ),
    ]


def total_lateral_force(
    components: list[LateralLoadComponent],
) -> float:
    return sum(
        component.force
        for component in components
    )


def total_lateral_moment(
    components: list[LateralLoadComponent],
) -> float:
    return sum(
        component.moment
        for component in components
    )


def ultimate_lateral_force(
    components: list[LateralLoadComponent],
) -> float:
    return sum(
        component.force * component.factor
        for component in components
    )


def ultimate_lateral_moment(
    components: list[LateralLoadComponent],
) -> float:
    return sum(
        component.moment * component.factor
        for component in components
    )