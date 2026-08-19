# base_action_adapter.py

from __future__ import annotations

from .base_actions import (
    BaseActionsResult,
    calculate_base_actions,
)
from .base_diagram import (
    BaseDiagramResult,
)


def calculate_base_actions_from_diagram(
    *,
    diagram: BaseDiagramResult,
    stability_e32: float,

    wall_load: float,
    wall_self_weight: float,
    earth_weight: float,
    water_weight: float,
    surcharge: float,
    line_load: float,

    base_width_m: float,
    wall_thickness_m: float,
    base_thickness_m: float,
    toe_length_m: float,
    heel_length_m: float,
    concrete_unit_weight: float,
    line_load_distance_m: float,

    outer_effective_depth_m: float,
    inner_effective_depth_m: float,

    load_factor: float,
) -> BaseActionsResult:
    """
    Adapt BaseDiagramResult into the legacy RCC61
    base-action calculation.

    Legacy mapping:

        Diagrams!P77 -> pressure_moment
        Diagrams!S77 -> heel_reaction
        Diagrams!V77 -> toe_reaction

        DATA!M48 -> BI
        DATA!G24 -> TW
        DATA!G25 -> TB
        DATA!F49 -> X
        DESIGN!G81 -> DBB
        DESIGN!G104 -> DBT
        DESIGN!D72 -> YFB

    Important legacy geometry rule:

        BI = B - toe - heel

    TW is passed separately and is NOT subtracted from B
    when calculating BI.

    This matches the legacy workbook geometry.

    Units supplied to this adapter are metres.
    calculate_base_actions() expects millimetres for
    geometry-related dimensions.
    """

    # ---------------------------------------------------------
    # BASIC VALIDATION
    # ---------------------------------------------------------

    if base_width_m <= 0:
        raise ValueError(
            "Base width must be positive."
        )

    if wall_thickness_m <= 0:
        raise ValueError(
            "Wall thickness must be positive."
        )

    if base_thickness_m <= 0:
        raise ValueError(
            "Base thickness must be positive."
        )

    if toe_length_m < 0:
        raise ValueError(
            "Toe length must be non-negative."
        )

    if heel_length_m < 0:
        raise ValueError(
            "Heel length must be non-negative."
        )

    if concrete_unit_weight < 0:
        raise ValueError(
            "Concrete unit weight must be non-negative."
        )

    if line_load_distance_m < 0:
        raise ValueError(
            "Line-load distance must be non-negative."
        )

    if outer_effective_depth_m <= 0:
        raise ValueError(
            "Outer effective depth must be positive."
        )

    if inner_effective_depth_m <= 0:
        raise ValueError(
            "Inner effective depth must be positive."
        )

    if load_factor < 0:
        raise ValueError(
            "Load factor must be non-negative."
        )

    # ---------------------------------------------------------
    # LEGACY BI
    #
    # Legacy:
    #
    #     BI = B - toe - heel
    #
    # Benchmark:
    #
    #     B   = 3500 mm
    #     toe = 1675 mm
    #     heel = 1675 mm
    #
    #     BI = 150 mm
    #
    # NOTE:
    # Wall thickness TW is NOT included in this subtraction.
    # TW is an independent legacy input.
    # ---------------------------------------------------------

    bi_m = (
        base_width_m
        - toe_length_m
        - heel_length_m
    )

    if bi_m <= 0:
        raise ValueError(
            "Legacy BI dimension must be positive."
        )

    # ---------------------------------------------------------
    # CONVERT METRES -> MILLIMETRES
    # ---------------------------------------------------------

    bi_mm = bi_m * 1000.0

    tw_mm = (
        wall_thickness_m * 1000.0
    )

    tb_mm = (
        base_thickness_m * 1000.0
    )

    line_load_distance_mm = (
        line_load_distance_m * 1000.0
    )

    outer_effective_depth_mm = (
        outer_effective_depth_m * 1000.0
    )

    inner_effective_depth_mm = (
        inner_effective_depth_m * 1000.0
    )

    # ---------------------------------------------------------
    # LEGACY BASE ACTION CALCULATION
    # ---------------------------------------------------------

    return calculate_base_actions(
        # -----------------------------------------------------
        # Diagrams!P77 / S77 / V77
        # -----------------------------------------------------

        diagram_p77=(
            diagram.pressure_moment
        ),

        diagram_s77=(
            diagram.heel_reaction
        ),

        diagram_v77=(
            diagram.toe_reaction
        ),

        # -----------------------------------------------------
        # STABILITY!E32
        # -----------------------------------------------------

        stability_e32=stability_e32,

        # -----------------------------------------------------
        # STABILITY!D39:D45
        # -----------------------------------------------------

        wall_load=wall_load,
        wall_self_weight=wall_self_weight,
        earth_weight=earth_weight,
        water_weight=water_weight,
        surcharge=surcharge,
        line_load=line_load,

        # -----------------------------------------------------
        # LEGACY GEOMETRY
        # -----------------------------------------------------

        bi_mm=bi_mm,
        tw_mm=tw_mm,
        tb_mm=tb_mm,

        qc=concrete_unit_weight,

        line_load_distance_mm=(
            line_load_distance_mm
        ),

        # -----------------------------------------------------
        # LEGACY DESIGN DEPTHS
        # -----------------------------------------------------

        outer_effective_depth_mm=(
            outer_effective_depth_mm
        ),

        inner_effective_depth_mm=(
            inner_effective_depth_mm
        ),

        # -----------------------------------------------------
        # DESIGN!D72
        # -----------------------------------------------------

        load_factor=load_factor,
    )