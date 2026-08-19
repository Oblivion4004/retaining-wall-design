# Legacy vs new requirements

## Status

- This file records legacy constraints and architectural issues found in the workbook.
- It does not decide whether these issues should remain in a future Indian-code system.

## Legacy behavior and constraints

### 1. Fixed wall-height check

- Legacy behavior: DATA!L26 uses `IF(H>3500+Tb,"WALL HEIGHT OVER 3.5m","")`
- Why it exists: workbook imposes a hard-coded height constraint
- Evidence: `DATA!L26`
- Problem for new system: any modern system must explicitly decide whether this limit is retained, relaxed, or replaced by code-specific checks
- Potential new-system requirement: wall-height validation rule must be configurable and traceable to chosen design code
- Status: legacy constraint retained as workbook evidence only

### 2. Fixed material-property validation checks

- Legacy behavior: DATA!L29, L30, L31 enforce practical ranges for concrete strength, steel strength, and cover
- Why it exists: workbook applies hard-coded validation messages (`UNREASONABLE fcu`, `CHECK fy`, `COVER > 40 mm`)
- Evidence: `DATA!L29`, `DATA!L30`, `DATA!L31`
- Problem for new system: these values require explicit code-compliance decision-making instead of raw workbook assumptions
- Potential new-system requirement: validation thresholds must be documented as either generic engineering checks or code-specific limits
- Status: legacy constraint retained as workbook evidence only

### 3. Workbook-driven status logic

- Legacy behavior: DATA!K7, DESIGN!K7, STABILITY!K8, STABILITY!K60, and related status cells are used to mark validity/failure states
- Why it exists: the workbook is organized as a single spreadsheet status/reporting model
- Evidence: `DATA!K7`, `DESIGN!K7`, `STABILITY!K8`, `STABILITY!K60`
- Problem for new system: status logic can easily be mistaken for a modern design algorithm without code evidence
- Potential new-system requirement: final pass/fail statements should be treated as workbook outputs, not as code logic until explicitly reconciled
- Status: legacy architecture retained as workbook structure only

### 4. Cross-sheet dependence

- Legacy behavior: formulas rely on cross-sheet references across DATA, WEIGHT, STABILITY, DESIGN, Crackwidth, and Diagrams
- Why it exists: the workbook is assembled as shared project-data and stage-gate calculations
- Evidence: dependency graph and workbook formulas
- Problem for new system: a new code engine must not silently inherit hidden spreadsheet assumptions
- Potential new-system requirement: dependency flow must be explicitly modeled and reviewed before implementation
- Status: tracked as structural requirement for future phase mapping

### 5. Hard-coded geometry and load terms

- Legacy behavior: formulas embed numeric relationships such as `3500`, `2/3`, `1000`, `200000`, and repeated geometry-thickness terms directly in the workbook
- Why it exists: formula logic was authored for a fixed spreadsheet workflow rather than a generalized system
- Evidence: inventory numeric constants and formulas such as `=IF(H>3500+Tb,...)` and `=C8/200000*...`
- Problem for new system: these are not self-documenting engineering requirements and should not be treated as code-ready decisions
- Potential new-system requirement: each hard-coded value must be mapped to a requirement and justified before implementation
- Status: legacy constraint retained as raw evidence only

## Summary

The workbook contains a number of fixed assumptions and validation checks that are legitimate legacy constraints but not automatically valid modern engineering requirements. These should be reviewed separately in the Indian-code reconciliation phase.
