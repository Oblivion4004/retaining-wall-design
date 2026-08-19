# Weight specification

## Status

- Verified from workbook evidence.
- This file documents the actual weight-related block in the legacy workbook without implementing new engineering calculations.

## Workbook block

The WEIGHT sheet contains 58 formulas and largely copies project metadata from DATA, then performs local weight calculations for bar and related sections.

## Observed structure

### Input propagation

The sheet starts with simple propagation from DATA:

- `C2 = DATA!C2`
- `C3 = DATA!C3`
- `C4 = DATA!C4`
- `H4 = DATA!H4`
- `I4 = DATA!I4`
- `K4 = IF(DATA!K4=0,"",DATA!K4+4)`

This confirms that the WEIGHT sheet is a downstream workbook block driven by shared DATA inputs.

### Reinforcement and section-weight terms

Later rows in WEIGHT appear to calculate section weights based on bar diameter and spacing variables:

- `E12 = INT((1000/SS)+1)`
- `G12 = _DIA2`
- `H12 = (H-Tb)+8*G12`
- `I12 = (3.1416*G12^2/4)*0.00785`
- `J12 = E12*H12/1000*I12`

The same pattern repeats for `E13..J13`, `E14..J14`, `E16..J16`, etc. This indicates repeated bar-count and weight calculations for different reinforcement locations and bar types.

## Likely function, based only on workbook evidence

The workbook is clearly calculating a reinforcement or self-weight component quantity, but the exact engineering category is not redefined beyond the formula evidence.

## Traceability

- Legacy sheet: WEIGHT
- Formula examples: `WEIGHT!J12`, `WEIGHT!J13`, `WEIGHT!J14`, `WEIGHT!J16`, `WEIGHT!J19`
- Inputs: `H`, `Tb`, `SS`, `S`, `FY`, `_DIA2`, `DIA`, `DESIGN!F61`, `DESIGN!E61`, `DESIGN!F121`, etc.
- Output: local weight / reinforcement volume terms

## Notes

- The workbook evidence supports a weight block, but not a new independent engineering application.
- No calculation is implemented beyond documenting the workbook’s actual structure.
