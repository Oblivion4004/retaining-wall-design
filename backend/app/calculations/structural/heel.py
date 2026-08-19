from __future__ import annotations

from dataclasses import dataclass

@dataclass(frozen=True)
class HeelDesignResult:
    """RCC design checks for the heel (inner base), per metre length.

    Units:
        reinforcement              mm²/m
        effective/neutral-axis depth and lever arm  mm
        design moment/resistance   kNm/m
        design shear/capacity      kN/m
        shear stress               N/mm²

    The section calculation follows the legacy workbook's
    ``DESIGN!G99:G111`` inner-base block.
    """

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


def calculate_heel_design(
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
) -> HeelDesignResult:
    """Design the retaining-wall heel (inner base) per metre length.

    ``design_moment_kNm`` and ``design_shear_kN`` are respectively the
    inner-base actions calculated from legacy ``DESIGN!D97`` and ``D96``.

    The heel-specific minimum-reinforcement rule is ``DESIGN!G99``:

        IF(FY < 460, 0.24 * 1000 * Tb / 100,
                     0.13 * 1000 * Tb / 100)

    The section equations reproduce ``DESIGN!G102, G104, N104:N111``.
    This intentionally differs from the outer-base threshold and retains the
    workbook's ``3.1416`` approximation in ``G102``.
    """

    if thickness_mm <= 0:
        raise ValueError("Heel thickness must be positive.")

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
        raise ValueError("Bar diameter must be positive.")

    if spacing_mm <= 0:
        raise ValueError("Bar spacing must be positive.")

    # Legacy DESIGN!G99: inner-base (heel) minimum reinforcement.
    minimum_steel = (
        (0.24 if steel_grade < 460.0 else 0.13)
        * 10.0
        * thickness_mm
    )

    # Legacy DESIGN!G102.
    provided_steel = (
        3.1416
        * bar_diameter_mm**2
        / 4.0
        * 1000.0
        / spacing_mm
    )

    # Legacy DESIGN!G104.
    effective_depth = (
        thickness_mm
        - cover_mm
        - bar_diameter_mm / 2.0
    )

    if effective_depth <= 0:
        raise ValueError("Effective depth must be positive.")

    # Legacy DESIGN!N104 and N105.
    neutral_axis_depth = (
        provided_steel
        * steel_grade
        / steel_gamma
        / (0.67 * concrete_grade / concrete_gamma * 900.0)
    )
    lever_arm = min(
        effective_depth - 0.45 * neutral_axis_depth,
        0.95 * effective_depth,
    )

    if lever_arm <= 0:
        raise ValueError("Calculated lever arm must be positive.")

    # Legacy DESIGN!N107:N111 and G107.
    steel_force_kN = (
        provided_steel * steel_grade / steel_gamma / 1000.0
    )
    half_effective_depth = 0.5 * effective_depth
    compression_concrete_force_kN = (
        0.67
        * concrete_grade
        / concrete_gamma
        * half_effective_depth
        * 900.0
        / 1000.0
    )
    compression_steel = max(
        0.0,
        (steel_force_kN - compression_concrete_force_kN)
        * 1000.0
        / (steel_grade / steel_gamma),
    )
    singly_reinforced_moment = (
        steel_force_kN * lever_arm / 1000.0
    )
    doubly_reinforced_moment = (
        steel_force_kN
        * (effective_depth - 0.45 * half_effective_depth)
        / 1000.0
        + compression_steel
        * (2.0 * effective_depth - thickness_mm)
        / 1000.0
    )
    moment_resistance = (
        doubly_reinforced_moment
        if neutral_axis_depth > half_effective_depth
        else singly_reinforced_moment
    )

    # Legacy DESIGN!G109:G111.
    reinforcement_ratio = provided_steel / (1000.0 * effective_depth)
    shear_stress = (
        0.632
        * min(100.0 * reinforcement_ratio, 3.0) ** 0.333333
        * max(400.0 / effective_depth, 1.0) ** 0.25
        * (min(concrete_grade, 40.0) / 25.0) ** 0.333333
    )
    shear_capacity = shear_stress * effective_depth

    return HeelDesignResult(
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
        reinforcement_ok=(
            provided_steel >= minimum_steel
        ),
        moment_ok=(
            moment_resistance >= abs(design_moment_kNm)
        ),
        shear_ok=(
            shear_capacity >= abs(design_shear_kN)
        ),
    )
