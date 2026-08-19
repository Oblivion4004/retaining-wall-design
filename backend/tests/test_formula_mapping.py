import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

INVENTORY = ROOT / "reference" / "extracted_formulas" / "formula_inventory.json"
MAPPING = ROOT / "reference" / "extracted_formulas" / "formula_mapping.json"
SCRIPT = ROOT / "tools" / "formula_mapping.py"


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_formula_mapping_script_runs():
    result = subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr
    assert MAPPING.exists()


def test_formula_mapping_preserves_formula_count():
    inventory = load_json(INVENTORY)
    mapping = load_json(MAPPING)

    inventory_records = (
        inventory.get("formulas", inventory.get("items", []))
        if isinstance(inventory, dict)
        else inventory
    )

    assert mapping["formula_count"] == len(inventory_records)
    assert len(mapping["formulas"]) == len(inventory_records)


def test_formula_mapping_preserves_formula_identity():
    inventory = load_json(INVENTORY)
    mapping = load_json(MAPPING)

    inventory_records = (
        inventory.get("formulas", inventory.get("items", []))
        if isinstance(inventory, dict)
        else inventory
    )

    original_ids = [record["id"] for record in inventory_records]
    mapped_ids = [record["id"] for record in mapping["formulas"]]

    assert mapped_ids == original_ids


def test_formula_mapping_does_not_claim_engineering_implementation():
    mapping = load_json(MAPPING)

    assert all(
        record["engineering_implementation"] is False
        for record in mapping["formulas"]
    )


def test_required_sheets_are_present():
    mapping = load_json(MAPPING)

    sheets = {record["sheet"] for record in mapping["formulas"]}

    expected = {
        "DATA",
        "STABILITY",
        "DESIGN",
        "WEIGHT",
        "Diagrams",
        "Crackwidth",
        "Notes",
    }

    assert expected.issubset(sheets)