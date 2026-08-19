from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

INVENTORY_FILE = (
    ROOT
    / "reference"
    / "extracted_formulas"
    / "formula_inventory.json"
)

MAPPING_FILE = (
    ROOT
    / "reference"
    / "extracted_formulas"
    / "formula_mapping.json"
)

OUTPUT_FILE = (
    ROOT
    / "reference"
    / "extracted_formulas"
    / "calculation_dependency_map.json"
)


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_records(data):
    if isinstance(data, list):
        return data

    return data.get(
        "formulas",
        data.get(
            "items",
            []
        ),
    )


def formula_key(sheet: str, cell: str) -> str:
    return f"{sheet}!{cell}"


def main():
    inventory = get_records(load_json(INVENTORY_FILE))
    mapping_data = load_json(MAPPING_FILE)
    mapping = get_records(mapping_data)

    mapping_by_id = {
        item["id"]: item
        for item in mapping
    }

    formulas_by_cell = {
        formula_key(item["sheet"], item["cell"]): item
        for item in inventory
    }

    dependencies = []
    sheet_edges = Counter()
    category_edges = Counter()

    reverse_dependencies = defaultdict(list)

    for record in inventory:
        source = formula_key(
            record["sheet"],
            record["cell"],
        )

        category = mapping_by_id.get(
            record["id"],
            {},
        ).get(
            "category",
            "UNKNOWN",
        )

        references = []

        for reference in record.get(
            "direct_cell_references",
            [],
        ):
            references.append(
                {
                    "type": "cell",
                    "reference": reference,
                    "resolved_formula": (
                        reference
                        if reference in formulas_by_cell
                        else None
                    ),
                }
            )

        for reference in record.get(
            "cross_sheet_references",
            [],
        ):
            references.append(
                {
                    "type": "cross_sheet",
                    "reference": reference,
                    "resolved_formula": (
                        reference
                        if reference in formulas_by_cell
                        else None
                    ),
                }
            )

        for reference in record.get(
            "defined_name_references",
            [],
        ):
            references.append(
                {
                    "type": "defined_name",
                    "reference": reference,
                    "resolved_formula": None,
                }
            )

        for dependency in references:
            target = dependency["reference"]

            dependencies.append(
                {
                    "source": source,
                    "source_id": record["id"],
                    "source_category": category,
                    "dependency_type": dependency["type"],
                    "target": target,
                    "target_formula": dependency["resolved_formula"],
                }
            )

            if dependency["resolved_formula"]:
                reverse_dependencies[
                    dependency["resolved_formula"]
                ].append(source)

                if "!" in target:
                    source_sheet = record["sheet"]
                    target_sheet = target.split("!", 1)[0]

                    if source_sheet != target_sheet:
                        sheet_edges[
                            f"{source_sheet}->{target_sheet}"
                        ] += 1

                target_record = formulas_by_cell.get(
                    dependency["resolved_formula"]
                )

                if target_record:
                    target_category = mapping_by_id.get(
                        target_record["id"],
                        {},
                    ).get(
                        "category",
                        "UNKNOWN",
                    )

                    category_edges[
                        f"{category}->{target_category}"
                    ] += 1

    sheet_counts = Counter(
        record["sheet"]
        for record in inventory
    )

    category_counts = Counter(
        mapping_by_id.get(
            record["id"],
            {},
        ).get(
            "category",
            "UNKNOWN",
        )
        for record in inventory
    )

    output = {
        "formula_count": len(inventory),

        "dependency_count": len(dependencies),

        "formula_sheet_counts": dict(
            sorted(sheet_counts.items())
        ),

        "formula_category_counts": dict(
            sorted(category_counts.items())
        ),

        "cross_sheet_edges": dict(
            sorted(sheet_edges.items())
        ),

        "category_edges": dict(
            sorted(category_edges.items())
        ),

        "dependencies": dependencies,

        "reverse_dependencies": {
            key: sorted(value)
            for key, value in sorted(
                reverse_dependencies.items()
            )
        },
    }

    OUTPUT_FILE.write_text(
        json.dumps(
            output,
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print(
        f"Formulas analysed: {len(inventory)}"
    )

    print(
        f"Dependencies found: {len(dependencies)}"
    )

    print(
        f"Cross-sheet edges: {sum(sheet_edges.values())}"
    )

    print(
        f"Output: {OUTPUT_FILE}"
    )


if __name__ == "__main__":
    main()