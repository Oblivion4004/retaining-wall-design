import json
import re
from collections import Counter
from datetime import date, datetime, time
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parents[1]
WB_PATH = ROOT / "reference" / "legacy_excel" / "RCC61_Basement_Wall_Extraction.xlsx"
OUT_DIR = ROOT / "reference" / "extracted_formulas"

FUNC_NAMES = {
    "IF", "IFERROR", "SUM", "MAX", "MIN", "AVERAGE", "COUNT", "ABS", "ROUND", "SQRT",
    "MOD", "INT", "LEN", "NOT", "AND", "OR", "DATE", "TODAY", "TEXT", "INDEX",
    "MATCH", "CHOOSE", "OFFSET", "INDIRECT", "VLOOKUP", "HLOOKUP", "LOOKUP", "N",
    "NA", "FALSE", "TRUE", "ERROR", "ISBLANK", "AVERAGEA", "AVERAGEIF", "NOW",
    "MINA", "MAXA", "COUNTIF", "SUMIF"
}

CATEGORY_HINTS = {
    "KA": "EARTH_PRESSURE",
    "KAC": "EARTH_PRESSURE",
    "Q": "EARTH_PRESSURE",
    "QS": "SURCHARGE",
    "COH": "SOIL",
    "H": "GEOMETRY",
    "HW": "GEOMETRY",
    "TB": "GEOMETRY",
    "AS": "REINFORCEMENT",
    "ASBB": "REINFORCEMENT",
    "MSS": "CRACK_WIDTH",
    "ACR": "CRACK_WIDTH",
    "FS": "STATUS",
    "OK": "STATUS",
    "PASS": "STATUS",
    "FAIL": "STATUS",
}

LEGACY_LIMIT_PATTERNS = [
    r"WALL HEIGHT OVER",
    r"UNREASONABLE fcu",
    r"CHECK fy",
    r"COVER > 40 mm",
    r">3500",
    r"COVER >",
]


def generate_formula_id(sheet: str, cell: str, index: int) -> str:
    prefix = sheet.upper()
    if prefix not in {"DATA", "STABILITY", "DESIGN", "WEIGHT", "DIAGRAMS", "CRACKWIDTH", "NOTES"}:
        prefix = "OTHER"
    return f"{prefix}-F-{index + 1:04d}"


def extract_defined_names(workbook_path: str) -> list[dict[str, str]]:
    path = ROOT / workbook_path if not Path(workbook_path).is_absolute() else Path(workbook_path)
    wb = load_workbook(path, data_only=False, read_only=True)
    names: list[dict[str, str]] = []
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


def extract_formula_references(formula: str, defined_names_set: set[str] | None = None) -> dict[str, list[str]]:
    direct_cells: list[str] = []
    cross_sheet: list[str] = []
    defined_names: list[str] = []
    all_refs: list[str] = []

    if not isinstance(formula, str):
        return {"direct_cells": direct_cells, "cross_sheet": cross_sheet, "defined_names": defined_names, "all_references": all_refs}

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


def extract_numeric_constants(formula: str) -> list[str]:
    constants: list[str] = []
    if not isinstance(formula, str):
        return constants
    for match in re.finditer(r"(?<![A-Za-z0-9_])(?:\d+\.\d+|\d+|\.\d+)(?![A-Za-z0-9_])", formula):
        value = match.group(0)
        if value not in constants:
            constants.append(value)
    return constants


def classify_formula_type(formula: str, refs: dict[str, list[str]], defined_names: list[str]) -> str:
    if not isinstance(formula, str):
        return "UNKNOWN"
    upper = formula.upper()
    if re.fullmatch(r"\s*=\s*([A-Za-z_][A-Za-z0-9_]*!)*\$?[A-Za-z]{1,3}\$?\d+\s*", formula):
        return "DIRECT_REFERENCE"
    if "LOOKUP(" in upper or "VLOOKUP(" in upper or "HLOOKUP(" in upper or "MATCH(" in upper:
        return "LOOKUP"
    if "MAX(" in upper or "MIN(" in upper:
        return "MAX_MIN"
    if "SUM(" in upper or "AVERAGE(" in upper or "COUNT(" in upper:
        return "AGGREGATION"
    if "IF(" in upper or "IFERROR(" in upper:
        return "IF_CONDITIONAL"
    if refs["cross_sheet"]:
        return "CROSS_SHEET"
    if defined_names:
        return "NAMED_RANGE"
    if any(ch in formula for ch in "+-*/^()"):
        return "ARITHMETIC"
    if "PASS" in upper or "FAIL" in upper or "OK" in upper or "NOT VALID" in upper:
        return "TEXT_STATUS"
    if refs["direct_cells"]:
        return "DIRECT_REFERENCE"
    return "UNKNOWN"


def infer_calculation_category(formula: str, defined_names: list[str]) -> str:
    if not isinstance(formula, str):
        return "UNKNOWN"
    upper = formula.upper()
    tokens = {token.upper() for token in re.findall(r"(?<![A-Za-z0-9_])([A-Za-z_][A-Za-z0-9_]*)(?![A-Za-z0-9_])", formula)}
    for token, category in CATEGORY_HINTS.items():
        if token in tokens:
            return category
    if "ACR" in tokens or "MSS" in tokens:
        return "CRACK_WIDTH"
    if "H" in tokens or "HW" in tokens or "TB" in tokens:
        return "GEOMETRY"
    if "KA" in tokens or "KAC" in tokens or "Q" in tokens:
        return "EARTH_PRESSURE"
    if defined_names:
        return "UNKNOWN"
    return "UNKNOWN"


def detect_explicit_legacy_limitations(formula: str) -> list[str]:
    if not isinstance(formula, str):
        return []
    hits = []
    for pattern in LEGACY_LIMIT_PATTERNS:
        if re.search(pattern, formula, re.I):
            hits.append(pattern)
    return hits


def json_safe(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, (list, tuple)):
        return [json_safe(item) for item in value]
    if isinstance(value, dict):
        return {str(key): json_safe(item) for key, item in value.items()}
    if isinstance(value, (date, datetime, time)):
        return value.isoformat()
    return str(value)


def build_inventory():
    formula_wb = load_workbook(WB_PATH, data_only=False, read_only=True)
    cache_wb = load_workbook(WB_PATH, data_only=True, read_only=True)
    formulas = []
    formula_by_cell = {}
    sheet_formula_counts: Counter[str] = Counter()
    defined_names = extract_defined_names(str(WB_PATH))
    defined_name_set = {item["name"] for item in defined_names}

    cross_sheet_count = 0
    named_reference_count = 0
    explicit_limit_count = 0

    for ws in formula_wb.worksheets:
        sheet = ws.title
        for row in ws.iter_rows():
            for cell in row:
                if not isinstance(cell.value, str) or not cell.value.startswith("="):
                    continue
                formula = cell.value
                try:
                    cached_value = cache_wb[sheet][cell.coordinate].value
                except Exception:
                    cached_value = None
                refs = extract_formula_references(formula, defined_name_set)
                formula_type = classify_formula_type(formula, refs, refs["defined_names"])
                category = infer_calculation_category(formula, refs["defined_names"])
                explicit_limits = detect_explicit_legacy_limitations(formula)
                if explicit_limits:
                    explicit_limit_count += 1
                if refs["cross_sheet"]:
                    cross_sheet_count += 1
                if refs["defined_names"]:
                    named_reference_count += 1

                record = {
                    "id": generate_formula_id(sheet, cell.coordinate, sheet_formula_counts[sheet]),
                    "sheet": sheet,
                    "cell": cell.coordinate,
                    "formula": formula,
                    "cached_value": json_safe(cached_value),
                    "direct_cell_references": refs["direct_cells"],
                    "cross_sheet_references": refs["cross_sheet"],
                    "defined_name_references": refs["defined_names"],
                    "formula_type": formula_type,
                    "likely_calculation_category": category,
                    "hard_coded_numeric_constants": extract_numeric_constants(formula),
                    "explicit_legacy_limitations": explicit_limits,
                    "verification_status": "VERIFIED_XLSX_EXTRACTION",
                }
                formulas.append(record)
                formula_by_cell[f"{sheet}!{cell.coordinate}"] = record
                sheet_formula_counts[sheet] += 1

    dependency_graph = []
    for record in formulas:
        references = []
        for ref in record["direct_cell_references"]:
            if "!" in ref:
                ref_sheet, ref_cell = ref.split("!", 1)
                target = f"{ref_sheet}!{ref_cell}"
            else:
                target = f"{record['sheet']}!{ref}"
            references.append({
                "referenced_cell": target,
                "contains_formula": target in formula_by_cell,
            })
        dependency_graph.append({
            "source": f"{record['sheet']}!{record['cell']}",
            "formula_id": record["id"],
            "references": references,
        })

    return {
        "workbook": str(WB_PATH.name),
        "sheet_count": len(formula_wb.sheetnames),
        "sheet_names": formula_wb.sheetnames,
        "formula_count_by_sheet": dict(sorted(sheet_formula_counts.items())),
        "total_formula_cells": len(formulas),
        "cross_sheet_formula_count": cross_sheet_count,
        "defined_name_count": len(defined_names),
        "actual_named_reference_count": named_reference_count,
        "explicit_legacy_limitation_count": explicit_limit_count,
        "defined_names": defined_names,
        "formula_inventory": formulas,
        "dependency_graph": dependency_graph,
    }


def write_outputs():
    OUT_DIR.mkdir(exist_ok=True)
    result = build_inventory()

    (OUT_DIR / "formula_inventory.json").write_text(json.dumps(result["formula_inventory"], indent=2), encoding="utf-8")
    (OUT_DIR / "named_ranges.json").write_text(json.dumps(result["defined_names"], indent=2), encoding="utf-8")
    (OUT_DIR / "dependency_graph.json").write_text(json.dumps(result["dependency_graph"], indent=2), encoding="utf-8")

    (OUT_DIR / "formula_statistics.md").write_text(
        "# Formula Statistics\n\n"
        "## Workbook\n\n"
        f"- Workbook analyzed: {result['workbook']}\n"
        f"- Total worksheets: {result['sheet_count']}\n"
        f"- Total formula cells: {result['total_formula_cells']}\n"
        f"- Formula cells per sheet: {result['formula_count_by_sheet']}\n"
        f"- Defined names: {result['defined_name_count']}\n"
        f"- Cross-sheet formulas: {result['cross_sheet_formula_count']}\n"
        f"- Actual named-reference formulas: {result['actual_named_reference_count']}\n"
        f"- Explicit legacy limitation count: {result['explicit_legacy_limitation_count']}\n"
        "\n## Notes\n\n"
        "- Counts were generated directly from the workbook with separate formula and cached-value loads.\n"
        "- Numeric constants are tracked separately from explicit legacy restrictions.\n",
        encoding="utf-8",
    )

    (OUT_DIR / "PHASE_2A_REPORT.md").write_text(
        "# Phase 2A Report\n\n"
        "## Workbook analyzed\n"
        f"- {result['workbook']}\n\n"
        "## Sheets found\n"
        f"- {', '.join(result['sheet_names'])}\n\n"
        "## Exact formula count\n"
        f"- {result['total_formula_cells']}\n\n"
        "## Formula count by sheet\n"
        + "\n".join(f"- {sheet}: {count}" for sheet, count in result['formula_count_by_sheet'].items()) + "\n\n"
        + "## Defined-name count\n"
        + f"- {result['defined_name_count']}\n\n"
        + "## Cross-sheet formula count\n"
        + f"- {result['cross_sheet_formula_count']}\n\n"
        + "## Actual named-reference count\n"
        + f"- {result['actual_named_reference_count']}\n\n"
        + "## Explicit legacy limitation count\n"
        + f"- {result['explicit_legacy_limitation_count']}\n\n"
        + "## Notes\n"
        + "- This pass uses separate formula and cached-value loads.\n"
        + "- Numeric constants are tracked separately from explicit legacy restrictions.\n"
        + "- No engineering formulas were implemented in this phase.\n",
        encoding="utf-8",
    )

    print(json.dumps({
        "workbook": result["workbook"],
        "sheet_count": result["sheet_count"],
        "total_formula_cells": result["total_formula_cells"],
        "formula_count_by_sheet": result["formula_count_by_sheet"],
        "defined_name_count": result["defined_name_count"],
        "cross_sheet_formula_count": result["cross_sheet_formula_count"],
        "actual_named_reference_count": result["actual_named_reference_count"],
        "explicit_legacy_limitation_count": result["explicit_legacy_limitation_count"],
    }, indent=2))


if __name__ == "__main__":
    write_outputs()
