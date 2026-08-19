from __future__ import annotations

from dataclasses import dataclass
from math import pi


@dataclass(frozen=True)
class BaseSectionResult:
    minimum_steel: float
    provided_steel: float

    effective_depth: float
    neutral_axis_depth: float
    lever_arm: float

    compression_steel: float
    moment_resistance: float

    reinforcement_ratio: float
    shear_stress: float
    shear_capacity: float

    reinforcement_ok: bool
    moment_ok: bool
    shear_ok: bool


def calculate_base_section(
    *,
    thickness_mm: float,
    cover_mm: float,
    concrete_grade: float,
    concrete_gamma: float,
    steel_grade: float,
    steel_gamma: float,
    design_moment_kNm: float,
    design_shear_kN: float,
    bar_diameter_mm: float,
    spacing_mm: float,
) -> BaseSectionResult:

    if thickness_mm <= 0:
        raise ValueError("Base thickness must be positive.")

    if cover_mm < 0:
        raise ValueError("Cover must be non-negative.")

    if concrete_grade <= 0:
        raise ValueError("Concrete grade must be positive.")

    if concrete_gamma <= 0:
        raise ValueError(
            "Concrete partial factor must be positive."
        )

    if steel_grade <= 0:
        raise ValueError("Steel grade must be positive.")

    if steel_gamma <= 0:
        raise ValueError(
            "Steel partial factor must be positive."
        )

    if bar_diameter_mm <= 0:
        raise ValueError(
            "Bar diameter must be positive."
        )

    if spacing_mm <= 0:
        raise ValueError(
            "Bar spacing must be positive."
        )

    # ---------------------------------------------------------
    # MINIMUM REINFORCEMENT
    #
    # Legacy outer-base formula:
    #
    # IF(FY<425,0.24,0.13)*10*Tb
    #
    # ---------------------------------------------------------

    minimum_steel = (
        (0.24 if steel_grade < 425.0 else 0.13)
        * 10.0
        * thickness_mm
    )

    # ---------------------------------------------------------
    # PROVIDED REINFORCEMENT
    #
    # (3.1416 * DIA^2 / 4) * (1000 / S)
    # ---------------------------------------------------------

    provided_steel = (
        (pi * bar_diameter_mm**2 / 4.0)
        * (1000.0 / spacing_mm)
    )

    # ---------------------------------------------------------
    # EFFECTIVE DEPTH
    #
    # Tb - CO - DIA/2
    # ---------------------------------------------------------

    effective_depth = (
        thickness_mm
        - cover_mm
        - bar_diameter_mm / 2.0
    )

    if effective_depth <= 0:
        raise ValueError(
            "Effective depth must be positive."
        )

    # ---------------------------------------------------------
    # NEUTRAL AXIS
    #
    # AS*FY/GS/(0.67*FCU/GC*900)
    # ---------------------------------------------------------

    neutral_axis_depth = (
        provided_steel
        * steel_grade
        / steel_gamma
        / (
            0.67
            * concrete_grade
            / concrete_gamma
            * 900.0
        )
    )

    # ---------------------------------------------------------
    # LEVER ARM
    #
    # MIN(d - 0.45*x, 0.95*d)
    # ---------------------------------------------------------

    lever_arm = min(
        effective_depth
        - 0.45 * neutral_axis_depth,
        0.95 * effective_depth,
    )

    if lever_arm <= 0:
        raise ValueError(
            "Calculated lever arm must be positive."
        )

    # ---------------------------------------------------------
    # STEEL FORCE
    #
    # N86 / N109 equivalent:
    #
    # AS * FY / GS / 1000
    #
    # kN
    # ---------------------------------------------------------

    steel_force = (
        provided_steel
        * steel_grade
        / steel_gamma
        / 1000.0
    )

    # ---------------------------------------------------------
    # SINGLY REINFORCED MOMENT CAPACITY
    #
    # N83 / N106:
    #
    # N86 * Z / 1000
    #
    # kNm
    # ---------------------------------------------------------

    singly_reinforced_moment = (
        steel_force
        * lever_arm
        / 1000.0
    )

    # ---------------------------------------------------------
    # LEGACY COMPRESSION-STEEL LOGIC
    #
    # N84 = 0.5 * DB
    # N85 = 0.67 * FCU/GC * N84 * 900 / 1000
    # N87 = (N86 - N85)*1000/(FY/GS)
    #
    # N88 =
    # N86*(DB - 0.45*N84)/1000
    # + N87*(2*DB - Tb)/1000000
    #
    # The same logic is used for both base sections.
    # ---------------------------------------------------------

    half_neutral_axis_limit = (
        0.5 * effective_depth
    )

    compression_concrete_force = (
        0.67
        * concrete_grade
        / concrete_gamma
        * half_neutral_axis_limit
        * 900.0
        / 1000.0
    )

    compression_steel = max(
        0.0,
        (
            steel_force
            - compression_concrete_force
        )
        * 1000.0
        / (
            steel_grade / steel_gamma
        ),
    )

    doubly_reinforced_moment = (
        (
            steel_force
            * (
                effective_depth
                - 0.45 * half_neutral_axis_limit
            )
        )
        / 1000.0
        +
        (
            compression_steel
            * (
                2.0 * effective_depth
                - thickness_mm
            )
        )
        / 1000.0
    )

    # Legacy workbook selects the compression-steel result
    # only when the neutral axis exceeds half the effective
    # depth.
    if neutral_axis_depth > half_neutral_axis_limit:
        moment_resistance = doubly_reinforced_moment
    else:
        moment_resistance = singly_reinforced_moment

    # ---------------------------------------------------------
    # SHEAR
    #
    # G86/G109:
    # AS/(1000*d)
    #
    # G87/G110:
    # 0.632
    # * MIN(100*AS/(1000*d),3)^0.333333
    # * MAX(400/d,1)^0.25
    # * (MIN(FCU,40)/25)^0.333333
    # ---------------------------------------------------------

    reinforcement_ratio = (
        provided_steel
        / (1000.0 * effective_depth)
    )

    shear_stress = (
        0.632
        * min(
            100.0 * reinforcement_ratio,
            3.0,
        ) ** 0.333333
        * max(
            400.0 / effective_depth,
            1.0,
        ) ** 0.25
        * (
            min(concrete_grade, 40.0)
            / 25.0
        ) ** 0.333333
    )

    # G88/G111:
    # VC * 1000*d / 1000
    shear_capacity = (
        shear_stress
        * effective_depth
    )

    # ---------------------------------------------------------
    # CHECKS
    # ---------------------------------------------------------

    reinforcement_ok = (
        provided_steel >= minimum_steel
    )

    moment_ok = (
        moment_resistance
        >= abs(design_moment_kNm)
    )

    shear_ok = (
        shear_capacity
        >= abs(design_shear_kN)
    )

    return BaseSectionResult(
        minimum_steel=minimum_steel,
        provided_steel=provided_steel,
        effective_depth=effective_depth,
        neutral_axis_depth=neutral_axis_depth,
        lever_arm=lever_arm,
        compression_steel=compression_steel,
        moment_resistance=moment_resistance,
        reinforcement_ratio=reinforcement_ratio,
        shear_stress=shear_stress,
        shear_capacity=shear_capacity,
        reinforcement_ok=reinforcement_ok,
        moment_ok=moment_ok,
        shear_ok=shear_ok,
    )