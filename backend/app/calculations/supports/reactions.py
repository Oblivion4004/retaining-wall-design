from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np


PressureFunction = Callable[[float], float]


@dataclass(frozen=True)
class SupportReaction:
    level: float
    reaction: float


@dataclass(frozen=True)
class WallSectionAction:
    index: int

    bottom: float
    top: float

    shear_bottom: float
    shear_top: float

    moment_bottom: float
    moment_top: float


@dataclass(frozen=True)
class SupportReactionResult:
    wall_height: float

    support_levels: tuple[float, ...]

    support_reactions: tuple[SupportReaction, ...]

    base_shear: float
    base_moment: float

    sections: tuple[WallSectionAction, ...]

    total_applied_load: float
    total_support_reaction: float

    equilibrium_error: float


def _beam_stiffness(
    *,
    length: float,
    flexural_rigidity: float,
) -> np.ndarray:
    if length <= 0:
        raise ValueError(
            "Beam element length must be positive."
        )

    factor = flexural_rigidity / length**3

    return factor * np.array(
        [
            [
                12.0,
                6.0 * length,
                -12.0,
                6.0 * length,
            ],
            [
                6.0 * length,
                4.0 * length**2,
                -6.0 * length,
                2.0 * length**2,
            ],
            [
                -12.0,
                -6.0 * length,
                12.0,
                -6.0 * length,
            ],
            [
                6.0 * length,
                2.0 * length**2,
                -6.0 * length,
                4.0 * length**2,
            ],
        ],
        dtype=float,
    )


def _uniform_load_vector(
    *,
    length: float,
    load: float,
) -> np.ndarray:
    return np.array(
        [
            load * length / 2.0,
            load * length**2 / 12.0,
            load * length / 2.0,
            -load * length**2 / 12.0,
        ],
        dtype=float,
    )


def _linear_load_vector(
    *,
    length: float,
    load_bottom: float,
    load_top: float,
) -> np.ndarray:
    """
    Consistent nodal load vector for a linearly varying
    distributed lateral load.

    load_bottom/load_top:
        kN/m2

    length:
        m

    Result:
        kN/m of wall at translational DOFs and kNm/m
        at rotational DOFs.
    """

    return np.array(
        [
            length * (7.0 * load_bottom + 3.0 * load_top) / 20.0,
            length**2
            * (
                3.0 * load_bottom
                + 2.0 * load_top
            )
            / 60.0,
            length * (3.0 * load_bottom + 7.0 * load_top) / 20.0,
            -length**2
            * (
                2.0 * load_bottom
                + 3.0 * load_top
            )
            / 60.0,
        ],
        dtype=float,
    )


def _solve_system(
    *,
    stiffness: np.ndarray,
    loads: np.ndarray,
    restrained_dofs: tuple[int, ...],
) -> np.ndarray:
    size = stiffness.shape[0]

    all_dofs = set(range(size))
    restrained = set(restrained_dofs)

    free_dofs = sorted(
        all_dofs - restrained
    )

    displacements = np.zeros(
        size,
        dtype=float,
    )

    if not free_dofs:
        return displacements

    kff = stiffness[
        np.ix_(free_dofs, free_dofs)
    ]

    ff = loads[free_dofs]

    try:
        displacements[free_dofs] = np.linalg.solve(
            kff,
            ff,
        )
    except np.linalg.LinAlgError as exc:
        raise ValueError(
            "Support arrangement produces a singular "
            "structural system."
        ) from exc

    return displacements


def _validate_pressure(
    pressure_function: PressureFunction,
    *,
    wall_height_m: float,
) -> None:
    sample_points = (
        0.0,
        wall_height_m / 2.0,
        wall_height_m,
    )

    for elevation in sample_points:
        pressure = float(
            pressure_function(elevation)
        )

        if pressure < 0:
            raise ValueError(
                "Pressure function must return "
                "non-negative pressure."
            )


def _calculate(
    *,
    wall_height: float,
    support_levels: tuple[float, ...],
    pressure_function: PressureFunction,
    flexural_rigidity: float,
) -> SupportReactionResult:

    wall_height_m = wall_height / 1000.0

    normalized_supports = tuple(
        sorted(set(support_levels))
    )

    for level in normalized_supports:
        if level <= 0:
            raise ValueError(
                "Support level must be above the wall base."
            )

        if level >= wall_height:
            raise ValueError(
                "Support level must be below the wall top."
            )

    _validate_pressure(
        pressure_function,
        wall_height_m=wall_height_m,
    )

    levels_mm = (
        0.0,
        *normalized_supports,
        float(wall_height),
    )

    levels_m = tuple(
        level / 1000.0
        for level in levels_mm
    )

    node_count = len(levels_m)
    dof_count = 2 * node_count

    stiffness = np.zeros(
        (dof_count, dof_count),
        dtype=float,
    )

    loads = np.zeros(
        dof_count,
        dtype=float,
    )

    for element_index in range(node_count - 1):
        bottom = levels_m[element_index]
        top = levels_m[element_index + 1]

        length = top - bottom

        q_bottom = float(
            pressure_function(bottom)
        )

        q_top = float(
            pressure_function(top)
        )

        ke = _beam_stiffness(
            length=length,
            flexural_rigidity=flexural_rigidity,
        )

        fe = _linear_load_vector(
            length=length,
            load_bottom=q_bottom,
            load_top=q_top,
        )

        start = 2 * element_index

        element_dofs = (
            start,
            start + 1,
            start + 2,
            start + 3,
        )

        for local_i, global_i in enumerate(
            element_dofs
        ):
            loads[global_i] += fe[local_i]

            for local_j, global_j in enumerate(
                element_dofs
            ):
                stiffness[
                    global_i,
                    global_j,
                ] += ke[
                    local_i,
                    local_j,
                ]

    restrained_dofs: list[int] = [
        0,
        1,
    ]

    for support_index in range(
        1,
        node_count - 1,
    ):
        restrained_dofs.append(
            2 * support_index
        )

    displacements = _solve_system(
        stiffness=stiffness,
        loads=loads,
        restrained_dofs=tuple(
            restrained_dofs
        ),
    )

    reactions = (
        stiffness @ displacements
        - loads
    )

    support_reactions: list[
        SupportReaction
    ] = []

    for support_index, level in enumerate(
        normalized_supports,
        start=1,
    ):
        dof = 2 * support_index

        reaction = -reactions[dof]

        support_reactions.append(
            SupportReaction(
                level=level / 1000.0,
                reaction=float(reaction),
            )
        )

    base_shear = float(
        -reactions[0]
    )

    base_moment = float(
        -reactions[1]
    )

    sections: list[
        WallSectionAction
    ] = []

    for element_index in range(
        node_count - 1
    ):
        bottom = levels_m[element_index]
        top = levels_m[element_index + 1]

        length = top - bottom

        q_bottom = float(
            pressure_function(bottom)
        )

        q_top = float(
            pressure_function(top)
        )

        ke = _beam_stiffness(
            length=length,
            flexural_rigidity=flexural_rigidity,
        )

        fe = _linear_load_vector(
            length=length,
            load_bottom=q_bottom,
            load_top=q_top,
        )

        start = 2 * element_index

        element_dofs = (
            start,
            start + 1,
            start + 2,
            start + 3,
        )

        element_displacement = displacements[
            list(element_dofs)
        ]

        end_forces = (
            ke @ element_displacement
            - fe
        )

        sections.append(
            WallSectionAction(
                index=element_index + 1,
                bottom=bottom,
                top=top,
                shear_bottom=float(
                    end_forces[0]
                ),
                shear_top=float(
                    end_forces[2]
                ),
                moment_bottom=float(
                    end_forces[1]
                ),
                moment_top=float(
                    end_forces[3]
                ),
            )
        )

    total_applied_load = float(
        sum(
            (
                pressure_function(
                    levels_m[index]
                )
                + pressure_function(
                    levels_m[index + 1]
                )
            )
            / 2.0
            * (
                levels_m[index + 1]
                - levels_m[index]
            )
            for index in range(
                len(levels_m) - 1
            )
        )
    )

    total_support_reaction = (
        base_shear
        + sum(
            reaction.reaction
            for reaction in support_reactions
        )
    )

    equilibrium_error = (
        total_applied_load
        - total_support_reaction
    )

    return SupportReactionResult(
        wall_height=wall_height_m,
        support_levels=tuple(
            level / 1000.0
            for level in normalized_supports
        ),
        support_reactions=tuple(
            support_reactions
        ),
        base_shear=base_shear,
        base_moment=base_moment,
        sections=tuple(sections),
        total_applied_load=total_applied_load,
        total_support_reaction=total_support_reaction,
        equilibrium_error=equilibrium_error,
    )


def calculate_support_reactions(
    *,
    wall_height: float,
    support_levels: tuple[float, ...] = (),
    lateral_load: float,
    flexural_rigidity: float = 1.0,
) -> SupportReactionResult:
    """
    Existing API.

    Keeps the original uniform-pressure behaviour.
    """

    if wall_height <= 0:
        raise ValueError(
            "Wall height must be positive."
        )

    if lateral_load < 0:
        raise ValueError(
            "Lateral load must be non-negative."
        )

    if flexural_rigidity <= 0:
        raise ValueError(
            "Flexural rigidity must be positive."
        )

    pressure = float(lateral_load)

    return _calculate(
        wall_height=wall_height,
        support_levels=support_levels,
        pressure_function=lambda _z: pressure,
        flexural_rigidity=flexural_rigidity,
    )


def calculate_support_reactions_variable(
    *,
    wall_height: float,
    support_levels: tuple[float, ...] = (),
    pressure_function: PressureFunction,
    flexural_rigidity: float = 1.0,
) -> SupportReactionResult:
    """
    New variable-pressure API.

    pressure_function receives elevation in metres
    measured from the wall base and returns pressure
    in kN/m2.
    """

    if wall_height <= 0:
        raise ValueError(
            "Wall height must be positive."
        )

    if flexural_rigidity <= 0:
        raise ValueError(
            "Flexural rigidity must be positive."
        )

    if not callable(pressure_function):
        raise TypeError(
            "pressure_function must be callable."
        )

    return _calculate(
        wall_height=wall_height,
        support_levels=support_levels,
        pressure_function=pressure_function,
        flexural_rigidity=flexural_rigidity,
    )

