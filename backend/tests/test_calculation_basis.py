import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

BASIS_FILE = (
    ROOT
    / "reference"
    / "code_reconciliation"
    / "calculation_basis.json"
)


def test_calculation_basis_exists():
    assert BASIS_FILE.exists()


def test_legacy_workbook_is_not_used_as_current_code_basis():
    data = json.loads(
        BASIS_FILE.read_text(encoding="utf-8")
    )

    assert data["legacy_workbook"]["indian_code_basis_established"] is False


def test_legacy_height_limit_is_not_inherited():
    data = json.loads(
        BASIS_FILE.read_text(encoding="utf-8")
    )

    assert (
        data["new_system_requirements"]["legacy_limit_3_5m_inherited"]
        is False
    )


def test_multiple_supports_are_explicitly_supported():
    data = json.loads(
        BASIS_FILE.read_text(encoding="utf-8")
    )

    assert data["new_system_requirements"]["multiple_supports"] is True
    assert (
        data["new_system_requirements"]["segment_wise_slenderness"]
        is True
    )


def test_engineering_calculations_remain_blocked_until_basis_is_verified():
    data = json.loads(
        BASIS_FILE.read_text(encoding="utf-8")
    )

    assert (
        "No engineering calculation formula"
        in data["implementation_rule"]
    )