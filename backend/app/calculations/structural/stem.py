from __future__ import annotations

from dataclasses import dataclass
from math import pi


@dataclass(frozen=True)
class StemReinforcementResult:
    face: str

    design_moment: float
    minimum_steel: float

    bar_diameter: float
    spacing: float
    provided_steel: float

    effective_depth: float
    neutral_axis_depth: float
    lever_arm: float

    compression_steel: float
    moment_resistance: float

    shear_demand: float
    shear_stress: float
    shear_capacity: float

    reinforcement_ok: bool
    moment_ok: bool
    shear_ok: bool


@dataclass(frozen=True)
class StemDesignResult:
    external: StemReinforcementResult
    internal: StemReinforcementResult

    wall_thickness: float
    concrete_grade: float
    steel_grade: float

    minimum_steel: float

    external_moment: float
    internal_moment: float

    external_shear: float
    internal_shear: float


def _minimum_steel(
    *,
    wall_thickness: float,
    steel_grade: float,
) -> float:
    """
    Legacy workbook:

        Min As =
            IF(FY < 425, 0.24, 0.13) * 10 * TW

    Result is mm² per metre.
    """

    percentage = (
        0.24
        if steel_grade < 425.0
        else 0.13
    )

    return percentage * 10.0 * wall_thickness


def _provided_steel(
    *,
    bar_diameter: float,
    spacing: float,
) -> float:
    """
    Legacy workbook:

        As = (pi * DIA² / 4) * (1000 / S)

    Result is mm² per metre.
    """

    if bar_diameter <= 0:
        raise ValueError("Bar diameter must be positive")

    if spacing <= 0:
        raise ValueError("Bar spacing must be positive")

    return (
        pi
        * bar_diameter**2
        / 4.0
        * 1000.0
        / spacing
    )


def _effective_depth(
    *,
    wall_thickness: float,
    cover: float,
    bar_diameter: float,
) -> float:
    """
    Legacy workbook:

        d = TW - CO - DIA/2
    """

    d = (
        wall_thickness
        - cover
        - bar_diameter / 2.0
    )

    if d <= 0:
        raise ValueError(
            "Effective depth must be positive"
        )

    return d


def _neutral_axis_depth(
    *,
    provided_steel: float,
    steel_grade: float,
    steel_gamma: float,
    concrete_grade: float,
    concrete_gamma: float,
) -> float:
    """
    Legacy workbook:

        x =
            AS*FY/GS
            /
            (0.67*FCU/GC*900)
    """

    return (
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


def _lever_arm(
    *,
    effective_depth: float,
    neutral_axis_depth: float,
) -> float:
    """
    Legacy workbook:

        z = MIN(d - 0.45*x, 0.95*d)
    """

    return min(
        effective_depth
        - 0.45 * neutral_axis_depth,
        0.95 * effective_depth,
    )


def _moment_resistance(
    *,
    provided_steel: float,
    steel_grade: float,
    steel_gamma: float,
    lever_arm: float,
) -> float:
    """
    Legacy workbook:

        Fs = AS * FY / GS / 1000
        Mr = Fs * z / 1000

    Result in kNm/m.
    """

    steel_force_kn = (
        provided_steel
        * steel_grade
        / steel_gamma
        / 1000.0
    )

    return (
        steel_force_kn
        * lever_arm
        / 1000.0
    )


def _compression_steel(
    *,
    provided_steel: float,
    steel_grade: float,
    steel_gamma: float,
    concrete_grade: float,
    concrete_gamma: float,
    effective_depth: float,
    wall_thickness: float,
) -> float:
    """
    Legacy workbook:

        Fcmax =
            0.67*FCU/GC*0.5*d*900/1000

        Fs =
            AS*FY/GS/1000

        As' =
            (N42-N41)*1000/(FY/GS)

    The workbook subsequently displays MAX(0, As')
    as the compression reinforcement requirement.
    """

    xmax = 0.5 * effective_depth

    fcmax = (
        0.67
        * concrete_grade
        / concrete_gamma
        * xmax
        * 900.0
        / 1000.0
    )

    fs = (
        provided_steel
        * steel_grade
        / steel_gamma
        / 1000.0
    )

    compression_steel = (
        (fs - fcmax)
        * 1000.0
        / (steel_grade / steel_gamma)
    )

    return max(
        0.0,
        compression_steel,
    )


def _shear_stress(
    *,
    provided_steel: float,
    effective_depth: float,
    concrete_grade: float,
) -> float:
    """
    Legacy RCC61 DESIGN formula:

        vc =
            0.632
            * MIN(100*AS/(1000*d),3)^0.333333
            * MAX(400/d,1)^0.25
            * (MIN(FCU,40)/25)^0.333333

    Result: N/mm²
    """

    reinforcement_ratio = (
        100.0
        * provided_steel
        / (1000.0 * effective_depth)
    )

    return (
        0.632
        * min(reinforcement_ratio, 3.0) ** 0.333333
        * max(400.0 / effective_depth, 1.0) ** 0.25
        * (min(concrete_grade, 40.0) / 25.0) ** 0.333333
    )


def _shear_provided_steel(
    *,
    bar_diameter: float,
    spacing: float,
) -> float:
    """
    Legacy RCC61 shear/top-wall reinforcement formula.

    Workbook DESIGN!I47:

        As = G47^2 * 3.142 / 4 * 1000 / MIN(S,SS)

    Uses 3.142 rather than mathematical pi.
    """

    if bar_diameter <= 0:
        raise ValueError("Bar diameter must be positive")

    if spacing <= 0:
        raise ValueError("Bar spacing must be positive")

    return (
        3.142
        * bar_diameter**2
        / 4.0
        * 1000.0
        / spacing
    )

def _shear_capacity(
    *,
    shear_stress: float,
    effective_depth: float,
) -> float:
    """
    Legacy RCC61 DESIGN formula:

        Vres = VC * 1000 * d / 1000

    Result in kN/m.
    """

    return (
        shear_stress
        * 1000.0
        * effective_depth
        / 1000.0
    )

def _design_face(
    *,
    face: str,
    design_moment: float,
    shear_demand: float,
    wall_thickness: float,
    cover: float,
    bar_diameter: float,
    spacing: float,
    shear_provided_steel: float,
    concrete_grade: float,
    concrete_gamma: float,
    steel_grade: float,
    steel_gamma: float,
) -> StemReinforcementResult:

    minimum_steel = _minimum_steel(
        wall_thickness=wall_thickness,
        steel_grade=steel_grade,
    )

    provided_steel = _provided_steel(
        bar_diameter=bar_diameter,
        spacing=spacing,
    )

    effective_depth = _effective_depth(
        wall_thickness=wall_thickness,
        cover=cover,
        bar_diameter=bar_diameter,
    )

    neutral_axis_depth = _neutral_axis_depth(
        provided_steel=provided_steel,
        steel_grade=steel_grade,
        steel_gamma=steel_gamma,
        concrete_grade=concrete_grade,
        concrete_gamma=concrete_gamma,
    )

    lever_arm = _lever_arm(
        effective_depth=effective_depth,
        neutral_axis_depth=neutral_axis_depth,
    )

    compression_steel = _compression_steel(
        provided_steel=provided_steel,
        steel_grade=steel_grade,
        steel_gamma=steel_gamma,
        concrete_grade=concrete_grade,
        concrete_gamma=concrete_gamma,
        effective_depth=effective_depth,
        wall_thickness=wall_thickness,
    )

    moment_resistance = _moment_resistance(
        provided_steel=provided_steel,
        steel_grade=steel_grade,
        steel_gamma=steel_gamma,
        lever_arm=lever_arm,
    )

    shear_stress = _shear_stress(
        provided_steel=shear_provided_steel,
        effective_depth=effective_depth,
        concrete_grade=concrete_grade,
    )

    shear_capacity = _shear_capacity(
        shear_stress=shear_stress,
        effective_depth=effective_depth,
    )

    reinforcement_ok = (
        provided_steel >= minimum_steel
    )

    moment_ok = (
        moment_resistance >= abs(design_moment)
    )

    shear_ok = (
        shear_capacity >= shear_demand
    )

    return StemReinforcementResult(
        face=face,
        design_moment=design_moment,
        minimum_steel=minimum_steel,
        bar_diameter=bar_diameter,
        spacing=spacing,
        provided_steel=provided_steel,
        effective_depth=effective_depth,
        neutral_axis_depth=neutral_axis_depth,
        lever_arm=lever_arm,
        compression_steel=compression_steel,
        moment_resistance=moment_resistance,
        shear_demand=shear_demand,
        shear_stress=shear_stress,
        shear_capacity=shear_capacity,
        reinforcement_ok=reinforcement_ok,
        moment_ok=moment_ok,
        shear_ok=shear_ok,
    )


def calculate_stem_design(
    *,
    wall_thickness: float,
    cover: float,
    concrete_grade: float,
    concrete_gamma: float,
    steel_grade: float,
    steel_gamma: float,

    external_moment: float,
    internal_moment: float,

    external_shear: float,
    internal_shear: float,

    external_bar_diameter: float,
    external_spacing: float,

    internal_bar_diameter: float,
    internal_spacing: float,
    top_bar_diameter: float = 12.0,
    top_spacing: float = 225.0,


    
) -> StemDesignResult:
    """
    Calculate reinforced-concrete stem design for one metre
    length of retaining wall.

    This follows the extracted legacy RCC61 DESIGN-sheet
    calculation chain.

    Units:
        wall_thickness       mm
        cover                mm
        concrete_grade       N/mm²
        steel_grade          N/mm²
        gamma values         -
        moments              kNm/m
        shear                kN/m
        bar diameter         mm
        spacing              mm
    """

    if wall_thickness <= 0:
        raise ValueError(
            "Wall thickness must be positive"
        )

    if cover < 0:
        raise ValueError(
            "Cover must be non-negative"
        )

    if concrete_grade <= 0:
        raise ValueError(
            "Concrete grade must be positive"
        )

    if concrete_gamma <= 0:
        raise ValueError(
            "Concrete partial factor must be positive"
        )

    if steel_grade <= 0:
        raise ValueError(
            "Steel grade must be positive"
        )

    if steel_gamma <= 0:
        raise ValueError(
            "Steel partial factor must be positive"
        )

    if external_shear < 0:
        raise ValueError(
            "External shear must be non-negative"
        )

    if internal_shear < 0:
        raise ValueError(
            "Internal shear must be non-negative"
        )

    external_shear_steel = _provided_steel(
        bar_diameter=external_bar_diameter,
        spacing=external_spacing,
    )

    internal_shear_steel = _shear_provided_steel(
        bar_diameter=top_bar_diameter,
        spacing=top_spacing,
    )

    external = _design_face(
        face="external",
        design_moment=external_moment,
        shear_demand=external_shear,
        wall_thickness=wall_thickness,
        cover=cover,
        bar_diameter=external_bar_diameter,
        spacing=external_spacing,
        shear_provided_steel=external_shear_steel,
        concrete_grade=concrete_grade,
        concrete_gamma=concrete_gamma,
        steel_grade=steel_grade,
        steel_gamma=steel_gamma,
    )

    internal = _design_face(
        face="internal",
        design_moment=internal_moment,
        shear_demand=internal_shear,
        wall_thickness=wall_thickness,
        cover=cover,
        bar_diameter=internal_bar_diameter,
        spacing=internal_spacing,
        shear_provided_steel=internal_shear_steel,
        concrete_grade=concrete_grade,
        concrete_gamma=concrete_gamma,
        steel_grade=steel_grade,
        steel_gamma=steel_gamma,
    )

    return StemDesignResult(
        external=external,
        internal=internal,
        wall_thickness=wall_thickness,
        concrete_grade=concrete_grade,
        steel_grade=steel_grade,
        minimum_steel=external.minimum_steel,
        external_moment=external_moment,
        internal_moment=internal_moment,
        external_shear=external_shear,
        internal_shear=internal_shear,
    )