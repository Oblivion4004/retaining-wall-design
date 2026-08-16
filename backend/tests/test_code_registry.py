from backend.app.code.registry import (
    STANDARDS,
    StandardRole,
    StandardStatus,
    get_standard,
    standards_for_role,
)


def test_retaining_wall_standard_is_registered():
    standard = get_standard("IS_14458_PART_8_2025")

    assert standard.code == "IS 14458 Part 8:2025"
    assert standard.status == StandardStatus.CURRENT
    assert standard.role == StandardRole.RETAINING_WALL


def test_retaining_wall_applicability_is_not_assumed():
    standard = get_standard("IS_14458_PART_8_2025")

    assert standard.applicability_verified is False


def test_is_456_is_registered():
    standard = get_standard("IS_456_2000")

    assert standard.code == "IS 456:2000"
    assert standard.role == StandardRole.STRUCTURAL_CONCRETE


def test_is_1904_is_registered():
    standard = get_standard("IS_1904_2021")

    assert standard.code == "IS 1904:2021"
    assert standard.status == StandardStatus.CURRENT


def test_is_875_part_2_is_registered():
    standard = get_standard("IS_875_PART_2_1987")

    assert standard.code == "IS 875 Part 2:1987"
    assert standard.role == StandardRole.IMPOSED_LOAD


def test_seismic_basis_remains_open():
    standard = get_standard("IS_1893")

    assert standard.status == StandardStatus.OPEN
    assert standard.applicability_verified is False


def test_each_standard_has_a_unique_registry_key():
    assert len(STANDARDS) == len(set(STANDARDS.keys()))


def test_standards_can_be_filtered_by_role():
    structural = standards_for_role(
        StandardRole.STRUCTURAL_CONCRETE
    )

    assert any(
        standard.code == "IS 456:2000"
        for standard in structural
    )