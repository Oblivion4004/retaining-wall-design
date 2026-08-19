from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BaseActionsResult:
    """
    Legacy RCC61 base actions.

    Units:
        shear  -> kN/m
        moment -> kNm/m

    The equations intentionally follow the legacy workbook
    DESIGN!D73, D74, D96 and D97.
    """

    outer_shear: float
    outer_moment: float

    inner_shear: float
    inner_moment: float


def calculate_base_actions(
    *,
    diagram_p77: float,
    diagram_s77: float,
    diagram_v77: float,

    stability_e32: float,

    wall_load: float,
    wall_self_weight: float,
    earth_weight: float,
    water_weight: float,
    surcharge: float,
    line_load: float,

    bi_mm: float,
    tw_mm: float,
    tb_mm: float,
    qc: float,
    line_load_distance_mm: float,

    outer_effective_depth_mm: float,
    inner_effective_depth_mm: float,

    load_factor: float,
) -> BaseActionsResult:
    """
    Reproduce the legacy RCC61 base action equations.

    Legacy references:

        OUTER BASE
        D73 = ultimate shear
        D74 = ultimate moment

        INNER BASE
        D96 = ultimate shear
        D97 = ultimate moment

    The parameters correspond to the quantities used by
    the legacy workbook.

    Units:
        BI, TW, TB, X, DBB, DBT -> mm
        QC                         -> kN/m3
        diagram actions            -> kN/m or kNm/m
        stability E32              -> kNm/m
        load_factor                -> dimensionless
    """

    if bi_mm <= 0:
        raise ValueError("BI must be positive.")

    if tw_mm <= 0:
        raise ValueError("TW must be positive.")

    if tb_mm <= 0:
        raise ValueError("Tb must be positive.")

    if outer_effective_depth_mm <= 0:
        raise ValueError(
            "Outer effective depth must be positive."
        )

    if inner_effective_depth_mm <= 0:
        raise ValueError(
            "Inner effective depth must be positive."
        )

    if qc < 0:
        raise ValueError(
            "Concrete unit weight must be non-negative."
        )

    if load_factor < 0:
        raise ValueError(
            "Load factor must be non-negative."
        )

    # ---------------------------------------------------------
    # Legacy line-load inclusion
    #
    # Workbook:
    #
    # IF((BI-X)<0,0,D45)
    #
    # ---------------------------------------------------------

    effective_line_load = (
        0.0
        if (bi_mm - line_load_distance_mm) < 0.0
        else line_load
    )

    # ---------------------------------------------------------
    # OUTER BASE - ULTIMATE SHEAR
    #
    # Legacy DESIGN!D73:
    #
    # (
    #   V77
    #   -
    #   (
    #       D42*(BI-DBB)/BI
    #       + D43*(BI-DBB)/BI
    #       + D44*(BI-DBB)/BI
    #       + IF((BI-X)<0,0,D45)
    #       + BI/1000*Tb/1000*QC
    #   )
    # ) * YFB
    #
    # ---------------------------------------------------------

    outer_base_loads = (
        earth_weight
        * (bi_mm - outer_effective_depth_mm)
        / bi_mm
        +
        water_weight
        * (bi_mm - outer_effective_depth_mm)
        / bi_mm
        +
        surcharge
        * (bi_mm - outer_effective_depth_mm)
        / bi_mm
        +
        effective_line_load
        +
        (bi_mm / 1000.0)
        * (tb_mm / 1000.0)
        * qc
    )

    outer_shear = (
        diagram_v77
        - outer_base_loads
    ) * load_factor

    # ---------------------------------------------------------
    # OUTER BASE - ULTIMATE MOMENT
    #
    # Legacy DESIGN!D74:
    #
    # (
    #   P77
    #   -
    #   (D42+D43+D44)*BI/1000/2
    #   -
    #   (
    #       IF((BI-X)<0,0,D45)*X/1000
    #       -
    #       BI/1000*Tb/1000*QC*BI/2/1000
    #   )
    # ) * YFB
    #
    # ---------------------------------------------------------

    outer_base_moment_loads = (
        (earth_weight + water_weight + surcharge)
        * (bi_mm / 1000.0)
        / 2.0
    )

    outer_line_load_moment = (
        effective_line_load
        * (line_load_distance_mm / 1000.0)
    )

    outer_base_self_weight_moment = (
        (bi_mm / 1000.0)
        * (tb_mm / 1000.0)
        * qc
        * (bi_mm / 2.0 / 1000.0)
    )

    outer_moment = (
        diagram_p77
        - outer_base_moment_loads
        - (
            outer_line_load_moment
            - outer_base_self_weight_moment
        )
    ) * load_factor

    # ---------------------------------------------------------
    # INNER BASE - ULTIMATE SHEAR
    #
    # Legacy DESIGN!D96:
    #
    # (
    #   S77
    #   -
    #   (
    #       D42
    #       + D39
    #       + D40
    #       + D43
    #       + D44
    #       + IF((BI-X)<0,0,D45)
    #       + (BI+TW)/1000*Tb/1000*QC
    #   )
    # ) * YFB
    #
    # ---------------------------------------------------------

    inner_base_self_weight = (
        ((bi_mm + tw_mm) / 1000.0)
        * (tb_mm / 1000.0)
        * qc
    )

    inner_base_loads = (
        earth_weight
        + wall_load
        + wall_self_weight
        + water_weight
        + surcharge
        + effective_line_load
        + inner_base_self_weight
    )

    inner_shear = (
        diagram_s77
        - inner_base_loads
    ) * load_factor

    # ---------------------------------------------------------
    # INNER BASE - ULTIMATE MOMENT
    #
    # Legacy DESIGN!D97:
    #
    # (
    #     D74/YFB
    #     + ABS(STABILITY!E32)
    # ) * YFB
    #
    # ---------------------------------------------------------

    outer_moment_before_factor = (
        outer_moment / load_factor
        if load_factor != 0.0
        else 0.0
    )

    inner_moment = (
        outer_moment_before_factor
        + abs(stability_e32)
    ) * load_factor

    return BaseActionsResult(
        outer_shear=outer_shear,
        outer_moment=outer_moment,
        inner_shear=inner_shear,
        inner_moment=inner_moment,
    )