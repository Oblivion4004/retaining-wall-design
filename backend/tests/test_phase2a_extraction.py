import re

from openpyxl import load_workbook

from tools.legacy_formula_inventory import (
    generate_formula_id,
    extract_defined_names,
    extract_formula_count_by_sheet,
    extract_formula_references,
)

WORKBOOK_PATH = "reference/legacy_excel/RCC61_Basement_Wall_Extraction.xlsx"


def test_formula_id_generation_is_deterministic():
    assert generate_formula_id("DATA", "A1", 0) == "DATA-F-0001"
    assert generate_formula_id("STABILITY", "A1", 0) == "STABILITY-F-0001"
    assert generate_formula_id("DESIGN", "A1", 1) == "DESIGN-F-0002"


def test_workbook_formula_count_matches_source_workbook():
    counts = extract_formula_count_by_sheet(WORKBOOK_PATH)
    assert sum(counts.values()) == 1183
    assert counts["DATA"] == 39
    assert counts["STABILITY"] == 124
    assert counts["DESIGN"] == 241
    assert counts["WEIGHT"] == 58
    assert counts["Diagrams"] == 668
    assert counts["Crackwidth"] == 52
    assert counts["Notes"] == 1


def test_defined_name_count_matches_source_workbook():
    names = extract_defined_names(WORKBOOK_PATH)
    assert len(names) == 111


def test_formula_reference_extraction_detects_cross_sheet_and_names():
    refs = extract_formula_references("=IF(DATA!$A$1>0,STABILITY!B2,_DIA2)")
    assert refs["direct_cells"] == ["DATA!$A$1", "STABILITY!B2"]
    assert refs["cross_sheet"] == ["DATA!$A$1", "STABILITY!B2"]
    assert refs["defined_names"] == ["_DIA2"]
    assert refs["all_references"] == ["DATA!$A$1", "STABILITY!B2", "_DIA2"]


def test_reference_uses_real_excel_formula_style():
    formula = "=SUM(DATA!$B$10:DATA!$B$33,MAX(1,2))"
    refs = extract_formula_references(formula)
    assert 'DATA!$B$10:DATA!$B$33' in refs['direct_cells']
    assert 'DATA!$B$10:DATA!$B$33' in refs['all_references']
    assert re.search(r'\bMAX\b', formula)


def test_cached_value_is_not_formula_text_when_cached_value_exists():
    formula_wb = load_workbook(WORKBOOK_PATH, data_only=False, read_only=True)
    cache_wb = load_workbook(WORKBOOK_PATH, data_only=True, read_only=True)
    seen = False
    for ws in formula_wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and cell.value.startswith("="):
                    cached = cache_wb[ws.title][cell.coordinate].value
                    if cached is not None and cached != cell.value:
                        seen = True
                        assert cached != cell.value
                        assert isinstance(cached, (int, float, str, bool, type(None))) or hasattr(cached, "isoformat")
                        break
            if seen:
                break
        if seen:
            break
    assert seen


def test_first_formula_ids_start_at_0001_per_sheet():
    assert generate_formula_id("DATA", "A1", 0) == "DATA-F-0001"
    assert generate_formula_id("STABILITY", "A1", 0) == "STABILITY-F-0001"
    assert generate_formula_id("DESIGN", "A1", 0) == "DESIGN-F-0001"
    assert generate_formula_id("WEIGHT", "A1", 0) == "WEIGHT-F-0001"
    assert generate_formula_id("Diagrams", "A1", 0) == "DIAGRAMS-F-0001"
    assert generate_formula_id("Crackwidth", "A1", 0) == "CRACKWIDTH-F-0001"
    assert generate_formula_id("Notes", "A1", 0) == "NOTES-F-0001"


def test_last_ids_match_sheet_counts():
    counts = extract_formula_count_by_sheet(WORKBOOK_PATH)
    assert generate_formula_id("DATA", "A1", counts["DATA"] - 1) == "DATA-F-0039"
    assert generate_formula_id("STABILITY", "A1", counts["STABILITY"] - 1) == "STABILITY-F-0124"
    assert generate_formula_id("DESIGN", "A1", counts["DESIGN"] - 1) == "DESIGN-F-0241"
    assert generate_formula_id("WEIGHT", "A1", counts["WEIGHT"] - 1) == "WEIGHT-F-0058"
    assert generate_formula_id("Diagrams", "A1", counts["Diagrams"] - 1) == "DIAGRAMS-F-0668"
    assert generate_formula_id("Crackwidth", "A1", counts["Crackwidth"] - 1) == "CRACKWIDTH-F-0052"
    assert generate_formula_id("Notes", "A1", counts["Notes"] - 1) == "NOTES-F-0001"


def test_explicit_legacy_limitations_are_separate_from_numeric_constants():
    formula = "=IF(H>3500+Tb,\"WALL HEIGHT OVER 3.5m\",\"\")"
    constants = re.findall(r"(?<![A-Za-z0-9_])(?:\d+\.\d+|\d+|\.\d+)(?![A-Za-z0-9_])", formula)
    assert constants == ["3500", "3"]
    assert "WALL HEIGHT OVER" in formula.upper()
    assert "3500" in constants
    assert "3.5" not in constants
