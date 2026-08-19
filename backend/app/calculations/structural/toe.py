from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ToeDesignResult:
    """RCC design checks for the toe (outer base), per metre length.

    Units:
        reinforcement                         mm²/m
        effective/neutral-axis depth, lever arm  mm
        design moment/resistance              kNm/m
        design shear/capacity                 kN/m
        shear stress                          N/mm²

    The section calculation follows the legacy workbook's
    ``DESIGN!G76:G88`` outer-base block.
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


def calculate_toe_design(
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
) -> ToeDesignResult:
    """Design the retaining-wall toe (outer base) per metre length.

    ``design_moment_kNm`` and ``design_shear_kN`` are respectively the
    outer-base actions calculated from legacy ``DESIGN!D74`` and ``D73``.

    The toe minimum-reinforcement rule is ``DESIGN!G76``:

        IF(FY < 425, 0.24, 0.13) * 10 * Tb

    The remaining section equations reproduce ``DESIGN!G79, G81:G88`` and
    ``N81:N88``, including the workbook's ``3.1416`` approximation in G79.
    """

    if thickness_mm <= 0:
        raise ValueError("Toe thickness must be positive.")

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

    # Legacy DESIGN!G76: outer-base (toe) minimum reinforcement.
    minimum_steel = (
        (0.24 if steel_grade < 425.0 else 0.13)
        * 10.0
        * thickness_mm
    )

    # Legacy DESIGN!G79.
    provided_steel = (
        3.1416
        * bar_diameter_mm**2
        / 4.0
        * 1000.0
        / spacing_mm
    )

    # Legacy DESIGN!G81.
    effective_depth = (
        thickness_mm
        - cover_mm
        - bar_diameter_mm / 2.0
    )

    if effective_depth <= 0:
        raise ValueError("Effective depth must be positive.")

    # Legacy DESIGN!N81 and N82.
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

    # Legacy DESIGN!N84:N88 and G83:G84.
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

    # Legacy DESIGN!G86:G88.
    reinforcement_ratio = provided_steel / (1000.0 * effective_depth)
    shear_stress = (
        0.632
        * min(100.0 * reinforcement_ratio, 3.0) ** 0.333333
        * max(400.0 / effective_depth, 1.0) ** 0.25
        * (min(concrete_grade, 40.0) / 25.0) ** 0.333333
    )
    shear_capacity = shear_stress * effective_depth

    return ToeDesignResult(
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
