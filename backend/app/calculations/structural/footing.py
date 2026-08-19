from __future__ import annotations

from dataclasses import dataclass
from math import pi


@dataclass(frozen=True)
class FootingSectionResult:
    minimum_steel: float
    provided_steel: float

    effective_depth: float
    neutral_axis_depth: float
    lever_arm: float

    moment_resistance: float

    reinforcement_ratio: float
    shear_stress: float
    shear_capacity: float

    reinforcement_ok: bool
    moment_ok: bool
    shear_ok: bool


def calculate_footing_section(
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
) -> FootingSectionResult:

    # =========================================================
    # MINIMUM REINFORCEMENT
    # Legacy workbook:
    # =IF(FY<425,0.24,0.13)*10*TW
    # =========================================================

    minimum_steel = (
        (0.24 if steel_grade < 425 else 0.13)
        * 10.0
        * thickness_mm
    )

    # =========================================================
    # PROVIDED REINFORCEMENT
    # Legacy workbook:
    # =(3.1416*f^2/4)*(1000/S)
    # =========================================================

    provided_steel = (
        (pi * bar_diameter_mm**2 / 4.0)
        * (1000.0 / spacing_mm)
    )

    # =========================================================
    # EFFECTIVE DEPTH
    # Legacy workbook:
    # d = TW - CO - DIA/2
    # =========================================================

    effective_depth = (
        thickness_mm
        - cover_mm
        - bar_diameter_mm / 2.0
    )

    # =========================================================
    # NEUTRAL AXIS DEPTH
    #
    # Legacy workbook:
    # x = AS*FY/GS/(0.67*FCU/GC*900)
    #
    # AS = provided steel
    # =========================================================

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

    # =========================================================
    # LEVER ARM
    #
    # z = MIN(d - 0.45*x, 0.95*d)
    # =========================================================

    lever_arm = min(
        effective_depth - 0.45 * neutral_axis_depth,
        0.95 * effective_depth,
    )

    # =========================================================
    # MOMENT RESISTANCE
    #
    # Fs = AS*FY/GS
    # Mr = Fs*z
    #
    # Workbook units:
    # AS in mm2
    # FY in N/mm2
    # z in mm
    # Result converted to kNm
    # =========================================================

    steel_force = (
        provided_steel
        * steel_grade
        / steel_gamma
    )

    moment_resistance = (
        steel_force
        * lever_arm
        / 1_000_000.0
    )

    # =========================================================
    # SHEAR STRESS RATIO
    #
    # 100As/(bd)
    #
    # Workbook:
    # =AS/(1000*d)
    #
    # Note:
    # this is the workbook's actual implementation.
    # =========================================================

    reinforcement_ratio = (
        provided_steel
        / (1000.0 * effective_depth)
    )

    # =========================================================
    # CONCRETE SHEAR STRESS
    #
    # Workbook:
    #
    # vc =
    # 0.632
    # * MIN(100As/(1000d),3)^0.333333
    # * MAX(400/d,1)^0.25
    # * (MIN(FCU,40)/25)^0.333333
    # =========================================================

    shear_stress = (
        0.632
        * min(100.0 * reinforcement_ratio, 3.0) ** 0.333333
        * max(400.0 / effective_depth, 1.0) ** 0.25
        * (min(concrete_grade, 40.0) / 25.0) ** 0.333333
    )

    # =========================================================
    # SHEAR CAPACITY
    #
    # Vres = VC * 1000*d/1000
    #      = VC*d
    #
    # Result in kN
    # =========================================================

    shear_capacity = (
        shear_stress
        * effective_depth
    )

    # =========================================================
    # CHECKS
    # =========================================================

    reinforcement_ok = (
        provided_steel >= minimum_steel
    )

    moment_ok = (
        moment_resistance >= abs(design_moment_kNm)
    )

    shear_ok = (
        shear_capacity >= abs(design_shear_kN)
    )

    return FootingSectionResult(
        minimum_steel=minimum_steel,
        provided_steel=provided_steel,
        effective_depth=effective_depth,
        neutral_axis_depth=neutral_axis_depth,
        lever_arm=lever_arm,
        moment_resistance=moment_resistance,
        reinforcement_ratio=reinforcement_ratio,
        shear_stress=shear_stress,
        shear_capacity=shear_capacity,
        reinforcement_ok=reinforcement_ok,
        moment_ok=moment_ok,
        shear_ok=shear_ok,
    )