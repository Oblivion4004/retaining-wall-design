from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class StandardStatus(str, Enum):
    CURRENT = "CURRENT"
    LEGACY = "LEGACY"
    CANDIDATE = "CANDIDATE"
    OPEN = "OPEN"


class StandardRole(str, Enum):
    RETAINING_WALL = "RETAINING_WALL"
    STRUCTURAL_CONCRETE = "STRUCTURAL_CONCRETE"
    DEAD_LOAD = "DEAD_LOAD"
    IMPOSED_LOAD = "IMPOSED_LOAD"
    FOUNDATION = "FOUNDATION"
    SEISMIC = "SEISMIC"
    SOIL = "SOIL"


@dataclass(frozen=True)
class StandardDefinition:
    code: str
    title: str
    year: int | None
    status: StandardStatus
    role: StandardRole
    applicability_verified: bool
    notes: str


STANDARDS: dict[str, StandardDefinition] = {
    "IS_14458_PART_8_2025": StandardDefinition(
        code="IS 14458 Part 8:2025",
        title=(
            "Retaining Wall for Hill Area — Guidelines — "
            "Part 8 Design of Reinforced Cement Concrete (RCC) "
            "Retaining Walls"
        ),
        year=2025,
        status=StandardStatus.CURRENT,
        role=StandardRole.RETAINING_WALL,
        applicability_verified=False,
        notes=(
            "Current BIS standard. Scope is RCC retaining walls for "
            "hill-area applications. Applicability to basement retaining "
            "walls must be verified before use as the governing basis."
        ),
    ),
    "IS_456_2000": StandardDefinition(
        code="IS 456:2000",
        title="Plain and Reinforced Concrete — Code of Practice",
        year=2000,
        status=StandardStatus.CURRENT,
        role=StandardRole.STRUCTURAL_CONCRETE,
        applicability_verified=True,
        notes=(
            "Candidate structural-concrete basis. Specific provisions "
            "must be verified before implementing individual calculations."
        ),
    ),
    "IS_875_PART_1": StandardDefinition(
        code="IS 875 Part 1",
        title=(
            "Design Loads (Other Than Earthquake) for Buildings and "
            "Structures — Dead Loads"
        ),
        year=1987,
        status=StandardStatus.CANDIDATE,
        role=StandardRole.DEAD_LOAD,
        applicability_verified=False,
        notes=(
            "Candidate source for dead-load/unit-weight information. "
            "Current BIS catalogue status and applicable edition must "
            "be checked before implementation."
        ),
    ),
    "IS_875_PART_2_1987": StandardDefinition(
        code="IS 875 Part 2:1987",
        title=(
            "Design Loads (Other Than Earthquake) for Buildings and "
            "Structures — Part 2 Imposed Loads"
        ),
        year=1987,
        status=StandardStatus.CURRENT,
        role=StandardRole.IMPOSED_LOAD,
        applicability_verified=False,
        notes=(
            "Candidate source for imposed building loads that may act "
            "as surcharge. The actual project load case must be "
            "identified before applying this standard."
        ),
    ),
    "IS_1904_2021": StandardDefinition(
        code="IS 1904:2021",
        title=(
            "General Requirements for Design and Construction of "
            "Foundations in Soils — Code of Practice"
        ),
        year=2021,
        status=StandardStatus.CURRENT,
        role=StandardRole.FOUNDATION,
        applicability_verified=True,
        notes=(
            "Current BIS standard covering general requirements for "
            "shallow, deep and special foundations."
        ),
    ),
    "IS_1893": StandardDefinition(
        code="IS 1893",
        title="Criteria for Earthquake Resistant Design of Structures",
        year=None,
        status=StandardStatus.OPEN,
        role=StandardRole.SEISMIC,
        applicability_verified=False,
        notes=(
            "The applicable current part and retaining-wall seismic "
            "provisions must be established before seismic calculations "
            "are implemented."
        ),
    ),
}


def get_standard(code: str) -> StandardDefinition:
    try:
        return STANDARDS[code]
    except KeyError as exc:
        raise KeyError(f"Unknown standard: {code}") from exc


def standards_for_role(
    role: StandardRole,
) -> list[StandardDefinition]:
    return [
        standard
        for standard in STANDARDS.values()
        if standard.role == role
    ]