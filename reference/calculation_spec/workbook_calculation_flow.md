# Workbook calculation flow

## Status

- Verified from dependency_graph.json and workbook formulas.
- This documents the legacy Excel sheet structure and cross-sheet dependencies only.
- This is NOT an engineering calculation pipeline and does NOT represent the future Python architecture.

## Important distinction

The workbook contains:

A. **Excel workbook dependency graph** (complex interdependencies between sheets and cells)
B. **Future engineering calculation architecture** (to be designed separately, not presented here)

This document covers only (A).

## Actual workbook cross-sheet dependencies

The workbook exhibits the following cross-sheet dependency relationships as derived from dependency_graph.json:

### Dependency matrix

| From | To | Type | Count |
|------|-----|------|-------|
| DATA | DESIGN | formula reference | 7 formulas with cross-sheet refs |
| DATA | STABILITY | formula reference | 7 formulas with cross-sheet refs |
| DATA | WEIGHT | formula reference | 7 formulas with cross-sheet refs |
| WEIGHT | DATA | formula reference | copies/mirrors |
| WEIGHT | DESIGN | formula reference | 23 formulas with cross-sheet refs |
| STABILITY | DATA | formula reference | 20 formulas with cross-sheet refs |
| STABILITY | DESIGN | formula reference | bidirectional |
| DESIGN | DATA | formula reference | bidirectional |
| DESIGN | STABILITY | formula reference | bidirectional |
| DESIGN | Crackwidth | formula reference | 67 formulas with cross-sheet refs |
| DESIGN | Diagrams | formula reference | 23 formulas with cross-sheet refs |
| Crackwidth | DATA | formula reference | 13 formulas with cross-sheet refs |
| Crackwidth | DESIGN | formula reference | 13 formulas with cross-sheet refs |
| Crackwidth | STABILITY | formula reference | 13 formulas with cross-sheet refs |
| Diagrams | DATA | formula reference | 23 formulas with cross-sheet refs |
| Diagrams | DESIGN | formula reference | 23 formulas with cross-sheet refs |
| Diagrams | STABILITY | formula reference | 23 formulas with cross-sheet refs |

### Key observations

1. **No strict layering**: The workbook is not organized as a simple sequential pipeline.
2. **Bidirectional dependencies**: DATA references STABILITY and DESIGN, but those sheets also reference DATA.
3. **Hub structure**: DESIGN appears to be the largest hub, with 67 formulas referencing other sheets and feeding into Crackwidth and Diagrams.
4. **Multiple output sheets**: Crackwidth and Diagrams are downstream but also reference back to DATA, DESIGN, and STABILITY.

## Sheet purposes (based on workbook structure only)

### DATA

- Central input and metadata sheet.
- Contains input validation checks and status aggregation.
- References STABILITY!K8, DESIGN!K7 to form overall validity status (DATA!K7).
- Formula evidence: `DATA!K7 = IF(AND(STABILITY!K8="OK",DESIGN!K7="OK",L26=""),"VALID","NOT VALID")`

### WEIGHT

- Mirrors project metadata from DATA.
- Contains reinforcement section and weight calculation formulas.
- References DESIGN values such as `DESIGN!F61`, `DESIGN!D121`, `DESIGN!E121`.
- Purpose from workbook structure: reinforcement and weight calculations.

### STABILITY

- Input/output bridge sheet.
- Reads DATA metadata and parameters.
- Generates status values (`K8`, `K60`) that are consumed by DATA and DESIGN.
- Contains pressure-resultant and bearing-related terms.

### DESIGN

- Largest hub: 67 formulas reference other sheets.
- Reads DATA parameters and STABILITY force/resultant values.
- Generates structural design status and reinforcement area calculations.
- Feeds Crackwidth and Diagrams.
- STATUS: `DESIGN!K7 = IF(AND(J39="OK",...),...)` aggregates many internal checks.

### Crackwidth

- Serviceability-type output.
- Reads from DATA, DESIGN, and STABILITY.
- Performs calculations with formulas like `C12 = C8/200000*ABS(STABILITY!E32)*1000000/Crackwidth!C11*(d-Crackwidth!C10)`.

### Diagrams

- Chart/annotation output sheet.
- References DATA (project labels), DESIGN (geometry), and STABILITY (force values).
- Formulas are coordinate and plotting expressions, not engineering calculations in this phase.

## Traceability to dependency_graph.json

All cross-sheet references are traceable to the dependency_graph.json inventory. No inferred dependencies are added.

## Note for future engineering design

The workbook's Excel structure is not intended to serve as the template for the future Python calculation architecture. The engineering system should be designed independently with its own logical flow, data model, and calculation order based on engineering requirements and code compliance, not based on the legacy spreadsheet topology.
