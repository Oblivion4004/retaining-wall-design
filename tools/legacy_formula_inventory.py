import json
import re
from pathlib import Path
from typing import Dict, List

from openpyxl import load_workbook


ROOT = Path(__file__).resolve().parents[1]
LEGACY_XLSX = ROOT / "reference" / "legacy_excel" / "RCC61_Basement_Wall_Extraction.xlsx"

FUNC_NAMES = {
    "IF", "IFERROR", "SUM", "MAX", "MIN", "AVERAGE", "COUNT", "ABS", "ROUND", "SQRT",
    "MOD", "INT", "LEN", "NOT", "AND", "OR", "DATE", "TODAY", "TEXT", "INDEX",
    "MATCH", "CHOOSE", "OFFSET", "INDIRECT", "VLOOKUP", "HLOOKUP", "LOOKUP", "N",
    "NA", "FALSE", "TRUE", "ERROR", "ISBLANK", "AVERAGEA", "AVERAGEIF", "NOW",
    "MINA", "MAXA", "COUNTIF", "SUMIF"
}


def generate_formula_id(sheet: str, cell: str, index: int) -> str:
    prefix = sheet.upper()
    if prefix not in {"DATA", "STABILITY", "DESIGN", "WEIGHT", "DIAGRAMS", "CRACKWIDTH", "NOTES"}:
        prefix = "OTHER"
    return f"{prefix}-F-{index + 1:04d}"


def extract_formula_count_by_sheet(workbook_path: str) -> Dict[str, int]:
    path = ROOT / workbook_path if not Path(workbook_path).is_absolute() else Path(workbook_path)
    wb = load_workbook(path, data_only=False, read_only=True)
    counts: Dict[str, int] = {}
    for ws in wb.worksheets:
        count = 0
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and cell.value.startswith("="):
                    count += 1
        counts[ws.title] = count
    return counts


def extract_defined_names(workbook_path: str) -> List[Dict[str, str]]:
    path = ROOT / workbook_path if not Path(workbook_path).is_absolute() else Path(workbook_path)
    wb = load_workbook(path, data_only=False, read_only=True)
    names: List[Dict[str, str]] = []
    for name, dn in wb.defined_names.items():
        ref = dn.attr_text or ""
        resolved_sheet = ""
        resolved_range = ""
        if ref and "!" in ref:
            left, right = ref.split("!", 1)
            if left and left not in {"#REF!", "#VALUE!"}:
                resolved_sheet = left
            if right:
                resolved_range = right
        else:
            resolved_range = ref
        status = "BROKEN_REFERENCE" if "#REF!" in ref else "VALID"
        names.append({
            "name": name,
            "scope": "Workbook",
            "reference": ref,
            "resolved_sheet": resolved_sheet,
            "resolved_range": resolved_range,
            "status": status,
        })
    return names


def extract_formula_references(formula: str, defined_names_set: set[str] | None = None) -> Dict[str, List[str]]:
    direct_cells: List[str] = []
    cross_sheet: List[str] = []
    defined_names: List[str] = []
    all_refs: List[str] = []

    if not isinstance(formula, str):
        return {
            "direct_cells": direct_cells,
            "cross_sheet": cross_sheet,
            "defined_names": defined_names,
            "all_references": all_refs,
        }

    cell_ref_pattern = re.compile(
        r"(?:[A-Za-z_][A-Za-z0-9_]*!)*(?:\$?[A-Za-z]{1,3}\$?\d+)(?::(?:[A-Za-z_][A-Za-z0-9_]*!)*(?:\$?[A-Za-z]{1,3}\$?\d+))?"
    )
    for token in cell_ref_pattern.findall(formula):
        token = token.strip()
        if not token:
            continue
        if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", token):
            continue
        direct_cells.append(token)
        all_refs.append(token)
        if "!" in token:
            cross_sheet.append(token)

    cleaned = formula
    for token in list(dict.fromkeys(direct_cells)):
        cleaned = cleaned.replace(token, " ")

    for token in re.findall(r"(?<![A-Za-z0-9_])([A-Za-z_][A-Za-z0-9_]*)(?![A-Za-z0-9_])", cleaned):
        token = token.strip()
        if not token or token.upper() in FUNC_NAMES:
            continue
        if re.fullmatch(r"\$?[A-Za-z]{1,3}\$?\d+", token):
            continue
        if defined_names_set is not None and token not in defined_names_set:
            continue
        if token not in all_refs and token not in defined_names:
            defined_names.append(token)
            all_refs.append(token)

    return {
        "direct_cells": direct_cells,
        "cross_sheet": cross_sheet,
        "defined_names": defined_names,
        "all_references": all_refs,
    }


def main() -> None:
    counts = extract_formula_count_by_sheet(str(LEGACY_XLSX))
    names = extract_defined_names(str(LEGACY_XLSX))
    summary = {
        "workbook": str(LEGACY_XLSX.name),
        "worksheets": list(counts.keys()),
        "formula_count_by_sheet": counts,
        "total_formula_cells": sum(counts.values()),
        "defined_names": names,
        "defined_name_count": len(names),
    }
    out_dir = ROOT / "reference" / "extracted_formulas"
    out_dir.mkdir(exist_ok=True)
    (out_dir / "formula_inventory.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
