from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "reference" / "extracted_formulas" / "formula_inventory.json"
CATEGORY_FILE = ROOT / "reference" / "extracted_formulas" / "formula_categories.json"
OUTPUT_FILE = ROOT / "reference" / "extracted_formulas" / "formula_mapping.json"


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def normalize_formula(value: Any) -> str:
    if not isinstance(value, str):
        return ""
    return value.upper().replace(" ", "")


def classify_formula(record: dict[str, Any]) -> tuple[str, str]:
    sheet = str(record.get("sheet", ""))
    cell = str(record.get("cell", ""))
    formula = normalize_formula(record.get("formula", ""))

    context = " ".join(
        str(record.get(key, ""))
        for key in (
            "likely_calculation_category",
            "formula_type",
            "label",
            "context",
        )
    ).upper()

    combined = f"{sheet} {cell} {formula} {context}"

    # ---------------------------------------------------------
    # Sheet-specific evidence
    # ---------------------------------------------------------

    if sheet.upper() == "CRACKWIDTH":
        return (
            "CRACK_WIDTH",
            "Sheet is explicitly dedicated to crack-width calculations.",
        )

    if sheet.upper() == "WEIGHT":
        return (
            "WEIGHT",
            "Sheet is explicitly dedicated to weight calculations.",
        )

    if sheet.upper() == "STABILITY":
        return (
            "STABILITY",
            "Sheet is explicitly dedicated to stability calculations.",
        )

    if sheet.upper() == "DESIGN":
        return (
            "STRUCTURAL_DESIGN",
            "Sheet is explicitly dedicated to structural design.",
        )

    if sheet.upper() == "DIAGRAMS":
        return (
            "DIAGRAM",
            "Sheet is explicitly dedicated to diagram/display formulas.",
        )

    # ---------------------------------------------------------
    # Explicit DATA-sheet formula evidence
    # ---------------------------------------------------------

    data_formula_categories = {
        "L26": (
            "VALIDATION",
            "Explicit legacy wall-height validation formula.",
        ),
        "K40": (
            "SURCHARGE",
            "Formula conditionally modifies the workbook surcharge quantity q based on Hw.",
        ),
        "F53": (
            "EARTH_PRESSURE",
            "Formula uses soil friction angle phi in an earth-pressure coefficient expression.",
        ),
        "I53": (
            "EARTH_PRESSURE",
            "Formula uses soil friction angle phi in an earth-pressure coefficient expression.",
        ),
        "H57": (
            "INTERMEDIATE",
            "Formula multiplies two row quantities and is treated as an intermediate workbook calculation.",
        ),
        "F58": (
            "INTERMEDIATE",
            "Formula calculates a geometric distance/lever arm from HE.",
        ),
        "H58": (
            "INTERMEDIATE",
            "Formula multiplies two row quantities and is treated as an intermediate workbook calculation.",
        ),
        "F59": (
            "INTERMEDIATE",
            "Formula calculates a geometric distance/lever arm from HE.",
        ),
        "H59": (
            "INTERMEDIATE",
            "Formula multiplies two row quantities and is treated as an intermediate workbook calculation.",
        ),
        "F60": (
            "INTERMEDIATE",
            "Formula calculates a geometric distance/lever arm from HE, X and a fixed angle.",
        ),
        "H60": (
            "INTERMEDIATE",
            "Formula multiplies two row quantities and is treated as an intermediate workbook calculation.",
        ),
        "F61": (
            "INTERMEDIATE",
            "Formula calculates a geometric distance/lever arm from HE, X and a fixed angle.",
        ),
        "H61": (
            "INTERMEDIATE",
            "Formula multiplies two row quantities and is treated as an intermediate workbook calculation.",
        ),
        "D62": (
            "WATER_PRESSURE",
            "Formula explicitly calculates a hydrostatic water thrust term from Hw.",
        ),
        "F62": (
            "WATER_PRESSURE",
            "Formula calculates the application location/lever arm associated with the hydrostatic water thrust.",
        ),
        "H62": (
            "WATER_PRESSURE",
            "Formula derives a quantity from the hydrostatic water-thrust row.",
        ),
    }

    if sheet.upper() == "DATA" and cell.upper() in data_formula_categories:
        return data_formula_categories[cell.upper()]

    # ---------------------------------------------------------
    # Explicit validation/status logic
    # ---------------------------------------------------------

    validation_patterns = (
        "VALID",
        "NOT VALID",
        "UNREASONABLE",
        "WALL HEIGHT OVER",
        "CHECK FY",
        "COVER >",
        "CHECK",
        "FAIL",
        "PASS",
    )

    if any(pattern in combined for pattern in validation_patterns):
        return (
            "VALIDATION",
            "Formula contains explicit workbook validation or status logic.",
        )

    # ---------------------------------------------------------
    # Explicit earth-pressure terminology
    # ---------------------------------------------------------

    earth_pressure_patterns = (
        "EARTH PRESSURE",
        "EARTH THRUST",
        "KA",
        "KAC",
        "ACTIVE PRESSURE",
        "PASSIVE PRESSURE",
        "AT REST",
        "KO",
    )

    if any(pattern in combined for pattern in earth_pressure_patterns):
        return (
            "EARTH_PRESSURE",
            "Formula contains explicit earth-pressure terminology.",
        )

    # ---------------------------------------------------------
    # Water / groundwater
    # ---------------------------------------------------------

    water_patterns = (
        "GROUNDWATER",
        "WATER PRESSURE",
        "HYDROSTATIC",
        "WATER TABLE",
    )

    if any(pattern in combined for pattern in water_patterns):
        return (
            "WATER_PRESSURE",
            "Formula contains explicit groundwater or hydrostatic terminology.",
        )

    # ---------------------------------------------------------
    # Surcharge
    # ---------------------------------------------------------

    surcharge_patterns = (
        "SURCHARGE",
        "LIVE LOAD",
        "IMPOSED LOAD",
    )

    if any(pattern in combined for pattern in surcharge_patterns):
        return (
            "SURCHARGE",
            "Formula contains explicit surcharge/load terminology.",
        )

    # ---------------------------------------------------------
    # Geometry
    # ---------------------------------------------------------

    geometry_patterns = (
        "WALL HEIGHT",
        "BASE WIDTH",
        "BASE THICKNESS",
        "TOP THICKNESS",
        "STEM",
        "TOE",
        "HEEL",
        "FOUNDATION DEPTH",
        "ELEVATION",
        "WALL THICKNESS",
    )

    if any(pattern in combined for pattern in geometry_patterns):
        return (
            "GEOMETRY",
            "Formula contains explicit wall geometry terminology.",
        )

    # ---------------------------------------------------------
    # Materials
    # ---------------------------------------------------------

    material_patterns = (
        "FCU",
        "FY",
        "CONCRETE",
        "STEEL",
        "COVER",
    )

    if any(pattern in combined for pattern in material_patterns):
        return (
            "MATERIAL",
            "Formula contains explicit material/design-strength terminology.",
        )

    # ---------------------------------------------------------
    # Soil
    # ---------------------------------------------------------

    soil_patterns = (
        "SOIL",
        "COHESION",
        "FRICTION",
        "UNIT WEIGHT",
        "PHI",
    )

    if any(pattern in combined for pattern in soil_patterns):
        return (
            "SOIL",
            "Formula contains explicit soil-property terminology.",
        )

    # ---------------------------------------------------------
    # Slenderness
    # ---------------------------------------------------------

    slenderness_patterns = (
        "SLENDER",
        "EFFECTIVE LENGTH",
        "EFFECTIVE HEIGHT",
        "SLENDERNESS",
    )

    if any(pattern in combined for pattern in slenderness_patterns):
        return (
            "SLENDERNESS",
            "Formula contains explicit slenderness terminology.",
        )

    # ---------------------------------------------------------
    # Cross-sheet dependencies
    # ---------------------------------------------------------

    if sheet.upper() == "DATA":
        if "WEIGHT!" in formula:
            return (
                "WEIGHT",
                "DATA formula directly references the dedicated WEIGHT sheet.",
            )

        if "STABILITY!" in formula:
            return (
                "STABILITY",
                "DATA formula directly references the dedicated STABILITY sheet.",
            )

        if "DESIGN!" in formula:
            return (
                "STRUCTURAL_DESIGN",
                "DATA formula directly references the dedicated DESIGN sheet.",
            )

    # ---------------------------------------------------------
    # Generic arithmetic / aggregation
    # ---------------------------------------------------------

    if formula.startswith("=SUM("):
        return (
            "INTERMEDIATE",
            "Formula is an aggregation whose engineering role is not established solely from formula syntax.",
        )

    if formula.startswith("=MAX("):
        return (
            "INTERMEDIATE",
            "Formula is a MAX aggregation whose engineering role is not established solely from formula syntax.",
        )

    if formula.startswith("=MIN("):
        return (
            "INTERMEDIATE",
            "Formula is a MIN aggregation whose engineering role is not established solely from formula syntax.",
        )

    if formula.startswith("=TODAY(") or formula.startswith("=DATE("):
        return (
            "INTERMEDIATE",
            "Formula provides workbook date metadata rather than an engineering calculation.",
        )

    # ---------------------------------------------------------
    # Unknown
    # ---------------------------------------------------------

    return (
        "UNKNOWN",
        "No sufficiently reliable workbook evidence for classification.",
    )


def map_formula(record: dict[str, Any]) -> dict[str, Any]:
    category, reason = classify_formula(record)

    return {
        "id": record.get("id"),
        "sheet": record.get("sheet"),
        "cell": record.get("cell"),
        "formula": record.get("formula"),
        "formula_type": record.get("formula_type"),
        "category": category,
        "classification_reason": reason,
        "engineering_implementation": False,
        "verification_status": record.get("verification_status"),
    }


def main() -> None:
    inventory = load_json(INPUT_FILE)
    load_json(CATEGORY_FILE)

    if isinstance(inventory, dict):
        records = inventory.get("formulas", inventory.get("items", []))
    else:
        records = inventory

    if not isinstance(records, list):
        raise ValueError("formula_inventory.json does not contain a formula record list")

    mapped = [map_formula(record) for record in records]

    output = {
        "source": str(INPUT_FILE.relative_to(ROOT)),
        "formula_count": len(mapped),
        "classification_policy": {
            "automatic_engineering_interpretation": False,
            "code_compliance_claim": False,
            "python_formula_translation": False,
        },
        "formulas": mapped,
    }

    OUTPUT_FILE.write_text(
        json.dumps(output, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(f"Mapped formulas: {len(mapped)}")
    print(f"Output: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()