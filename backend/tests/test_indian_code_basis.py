from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

CODE_BASIS = (
    ROOT
    / "reference"
    / "code_reconciliation"
    / "indian_code_basis.md"
)


def test_indian_code_basis_document_exists():
    assert CODE_BASIS.exists()


def test_is_14458_part_8_is_identified():
    text = CODE_BASIS.read_text(encoding="utf-8")

    assert "IS 14458 (Part 8):2025" in text


def test_is_456_is_identified():
    text = CODE_BASIS.read_text(encoding="utf-8")

    assert "IS 456:2000" in text


def test_legacy_workbook_is_not_current_code_basis():
    text = CODE_BASIS.read_text(encoding="utf-8")

    assert "NOT treated as the current Indian-code calculation basis" in text


def test_multiple_supports_are_required():
    text = CODE_BASIS.read_text(encoding="utf-8")

    assert "multiple props" in text.lower()
    assert "arbitrary support elevations" in text.lower()


def test_segment_wise_slenderness_is_required():
    text = CODE_BASIS.read_text(encoding="utf-8")

    assert "Segment-Wise Slenderness" in text