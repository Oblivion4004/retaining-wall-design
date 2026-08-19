# Structural design specification

## Status

- Verified from workbook evidence.
- This section records the legacy structural design blocks that are actually present in the workbook, without implementing new engineering calculations.

## Structural design blocks found

The DESIGN sheet contains the bulk of the structural-check logic. It references DATA and STABILITY and it builds reinforcement-area and bar-design quantities.

### Major workbook evidence

- DESIGN!K7: `=IF(AND(J39="OK",J40="OK",J44="OK",J50="OK",J53="OK",J59="OK",J60="OK",J61="OK",J78="OK",J79="OK",J84="OK",J88="OK",J92="OK",J101="OK",J102="OK",J107="OK",J111="OK",J112="OK",J113="OK",J114="OK"),"OK","FAIL")`
- DESIGN!G10: `=(0.1*FCU*1000*TW)/1000`
- DESIGN!J10: `=IF(G10>1.4*WGK+1.6*WQK,"OK","FAIL")`
- DESIGN!E40: `(3.1416*DIA^2/4)*(1000/S)`
- DESIGN!E41: `=TW-CO-DIA/2`
- DESIGN!G40: `(3.1416*_DIA2^2/4)*(1000/SS)`
- DESIGN!G79: `(3.1416*DIABB^2/4)*(1000/SBB)`
- DESIGN!G102: `(3.1416*DIABT^2/4)*(1000/SBT)`
- DESIGN!G104: `=Tb-CO-DIABT/2`

## Structural block classification

### DESIGN-001: overall design status

- Legacy sheet: DESIGN
- Legacy cell: K7
- Formula: overall design pass/fail aggregator
- Inputs: many J-row status checks and workbook-specific checks
- Purpose: workbook determines whether the design passes the set of internal checks
- Confidence: high
- Status: documented as legacy status logic only

### DESIGN-002: reinforcement area / bar geometry

- Legacy sheet: DESIGN
- Legacy cells: E40, E41, G40, G79, G102, G104
- Formula examples:
  - `=(3.1416*DIA^2/4)*(1000/S)`
  - `=TW-CO-DIA/2`
  - `=(3.1416*DIABT^2/4)*(1000/SBT)`
- Inputs: `DIA`, `_DIA2`, `SS`, `SBB`, `SBT`, `TW`, `CO`, `Tb`
- Purpose: calculates reinforcement and bar-placement quantities for design checks
- Dependencies: DATA, MATERIAL inputs, and reinforcement layout values
- Confidence: high
- Status: traced only, no implementation

### DESIGN-003: load-combination check

- Legacy sheet: DESIGN
- Legacy cells: G10, I10, J10
- Formula: `=IF(G10>1.4*WGK+1.6*WQK,"OK","FAIL")`
- Inputs: `WGK`, `WQK`, `FCU`, `TW`
- Purpose: workbook applies a load-combination status check
- Confidence: medium
- Status: legacy-only documentation

## Notes

- The workbook clearly contains a structural design section, but this phase does not interpret those checks as modern code compliance.
- The design section is treated as a legacy calculation block with traceability back to raw cells and formulas only.
