# Unknowns

## Status

- This file records points where the engineering meaning cannot yet be confidently established from the workbook alone.
- No guessing is added.

## Unknown items

### UNKNOWN-001: exact structural meaning of many STABILITY formulas

- Evidence: STABILITY sheet includes many rows with moment, force, and eccentricity formulas, but the exact design classification is not always clear from the inventory alone.
- Reason unresolved: the workbook does not include a clean narrative labeling of each block.
- Impact: the new system should not assume sliding, overturning, or bearing without explicit workbook evidence.

### UNKNOWN-002: exact meaning of several pressure-resultant terms

- Evidence: `M15`, `M16`, `M17`, `G53`, `K60`, and related formulas show force/resultant expressions, but not a clean named engineering description.
- Reason unresolved: workbook formulas are technical but the labels are not always explicit.
- Impact: should remain as legacy evidence until the workbook or legacy documentation is reviewed more deeply.

### UNKNOWN-003: exact calculation intent behind some DESIGN status rows

- Evidence: DESIGN row `K7` is a gate that aggregates many status checks.
- Reason unresolved: the workbook does not provide a separate narrative for every J-row status cell.
- Impact: their exact engineering intent must remain traceable to workbook evidence only until a later review.

### UNKNOWN-004: exact purpose of some chart-generation formulas in Diagrams

- Evidence: Diagrams contains many repeated formula patterns with variables like `XX`, `ECCY`, `BP`, `VL`, and `B`.
- Reason unresolved: these appear to be plotting or parameter-sweep expressions, but not all purposes are explicit.
- Impact: do not treat them as independent engineering calculations.

### UNKNOWN-005: exact code lineage of formulas

- Evidence: workbook labels reference legacy BS-style guidance, but the Phase 3 documentation intentionally does not infer Indian-code compliance.
- Reason unresolved: the present phase is workbook forensic only.
- Impact: code reconciliation belongs in a later phase.

## Rule

Any item that cannot be tied to a raw Excel formula and a clear workbook cell remains in this file until evidence is sufficient.
