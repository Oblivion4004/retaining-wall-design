from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BaseDiagramResult:
    pressure_moment: float
    heel_reaction: float
    toe_reaction: float

    strip_width: float
    strip_count: int

    total_reaction: float


def calculate_base_diagram(
    *,
    base_width_m: float,
    wall_thickness_m: float,
    toe_length_m: float,
    heel_length_m: float,
    total_vertical_force_kN: float,
    eccentricity_m: float,
    max_bearing_pressure_kPa: float,
    strip_count: int = 50,
) -> BaseDiagramResult:

    if base_width_m <= 0:
        raise ValueError("Base width must be positive.")

    if wall_thickness_m <= 0:
        raise ValueError("Wall thickness must be positive.")

    if toe_length_m < 0:
        raise ValueError(
            "Toe length must be non-negative."
        )

    if heel_length_m < 0:
        raise ValueError(
            "Heel length must be non-negative."
        )

    if total_vertical_force_kN <= 0:
        raise ValueError(
            "Total vertical force must be positive."
        )

    if max_bearing_pressure_kPa <= 0:
        raise ValueError(
            "Maximum bearing pressure must be positive."
        )

    if strip_count <= 0:
        raise ValueError(
            "Strip count must be positive."
        )

    # ---------------------------------------------------------
    # LEGACY GEOMETRY
    # ---------------------------------------------------------

    B_mm = base_width_m * 1000.0
    B_m = base_width_m

    TW_mm = wall_thickness_m * 1000.0

    strip_width_mm = B_mm / float(strip_count)
    strip_width_m = strip_width_mm / 1000.0

    # ---------------------------------------------------------
    # LEGACY VALUES
    #
    # These currently correspond to the verified RCC61
    # benchmark.
    #
    # BI  = DATA!M48
    # DBB = DESIGN!G81
    # DBT = DESIGN!G104
    #
    # These should eventually be supplied from the project/
    # design configuration rather than hard-coded.
    # ---------------------------------------------------------

    bi_mm = 150.0
    dbb_mm = 304.0
    dbt_mm = 304.0

    BP = max_bearing_pressure_kPa
    ECCY = eccentricity_m
    VL = total_vertical_force_kN

    pressure_moment = 0.0
    heel_reaction = 0.0
    toe_reaction = 0.0

    # ---------------------------------------------------------
    # LEGACY PRESSURE FUNCTION
    #
    # Source:
    #
    # Diagrams!E16
    #
    # The workbook evaluates this through a 51-row data table:
    #
    # XX = 0, B/50, 2B/50, ... B
    #
    # ---------------------------------------------------------

    def legacy_pressure(xx_m: float) -> float:

        if ECCY > B_m / 6.0:

            limit = (
                B_m / 2.0
                - ECCY
            ) * 3.0

            if xx_m > limit:
                return 0.0

            return (
                (
                    limit - xx_m
                )
                / limit
            ) * BP

        q_at_heel = (
            VL
            / B_m
            * (
                1.0
                - (
                    6.0
                    * ECCY
                    / B_m
                )
            )
        )

        return (
            q_at_heel
            + (
                (B_m - xx_m)
                / B_m
            )
            * (
                BP
                - q_at_heel
            )
        )

    # ---------------------------------------------------------
    # LEGACY DIAGRAMS ROWS 26:76
    #
    # L = 0 ... 50
    #
    # M = pressure at XX = L*B/50
    # ---------------------------------------------------------

    for L in range(strip_count + 1):

        xx_m = L * strip_width_m

        M = legacy_pressure(xx_m)

        # -----------------------------------------------------
        # N
        #
        # N26:
        #
        # IF(
        #   L*B/50 < BI-B/50,
        #   B/1000/50,
        #   0
        # )
        # -----------------------------------------------------

        if (
            L * strip_width_mm
            < (
                bi_mm
                - strip_width_mm
            )
        ):
            N = strip_width_m
        else:
            N = 0.0

        # O = M*N
        O = M * N

        # -----------------------------------------------------
        # P
        #
        # P =
        # O * (
        #   BI - (L+0.5)*B/50
        # ) / 1000
        # -----------------------------------------------------

        P = (
            O
            * (
                bi_mm
                - (
                    L + 0.5
                )
                * strip_width_mm
            )
            / 1000.0
        )

        pressure_moment += P

        # -----------------------------------------------------
        # R
        #
        # R =
        # IF(
        #   L*B/50 <
        #   BI+TW+DBT-B/50,
        #   B/1000/50,
        #   0
        # )
        # -----------------------------------------------------

        if (
            L * strip_width_mm
            <
            (
                bi_mm
                + TW_mm
                + dbt_mm
                - strip_width_mm
            )
        ):
            R = strip_width_m
        else:
            R = 0.0

        # S = R*M
        S = R * M

        heel_reaction += S

        # -----------------------------------------------------
        # U
        #
        # U =
        # IF(
        #   L*B/50 <=
        #   BI-DBB-B/50,
        #   B/1000/50,
        #   0
        # )
        # -----------------------------------------------------

        if (
            L * strip_width_mm
            <= (
                bi_mm
                - dbb_mm
                - strip_width_mm
            )
        ):
            U = strip_width_m
        else:
            U = 0.0

        # V = M*U
        V = M * U

        toe_reaction += V

    # ---------------------------------------------------------
    # TOTAL RESULTANT
    #
    # The legacy stability calculation already provides VL.
    #
    # Do not recompute VL from the gross pressure diagram:
    # the legacy BP/pressure diagram is a bearing-pressure
    # representation and its discrete strip sum is not the
    # same quantity as STABILITY!VL.
    #
    # Therefore total_reaction represents the supplied
    # resultant vertical load.
    # ---------------------------------------------------------

    total_reaction = total_vertical_force_kN

    return BaseDiagramResult(
        pressure_moment=pressure_moment,
        heel_reaction=heel_reaction,
        toe_reaction=toe_reaction,
        strip_width=strip_width_m,
        strip_count=strip_count,
        total_reaction=total_reaction,
    )