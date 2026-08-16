# Diagram formula analysis

## Status

- Verified from worksheet evidence.
- This section documents repeated diagram patterns in the legacy workbook without inventing new plotting logic.

## Workbook evidence

The Diagrams sheet contains 668 formulas and is dominated by repeated coordinate/plotting expressions. It is not treated as 668 separate engineering calculations.

## Repeated pattern families

### DIAG-001: project-title label propagation

- Sheet: Diagrams
- Range: B1–B4, U3–U4
- Representative formulas:
  - `B1 = DATA!C2`
  - `B2 = DATA!C4`
  - `B3 = DATA!C5`
  - `U3 = DATA!H3&"   "&DATA!H4&"     "&DATA!K5&"   "&DATA!K6`
  - `U4 = STABILITY!$I$4`
- Changing variables: project metadata, sheet labels, stability summary cell
- Fixed variables: string concatenation and plot labels
- Likely purpose: sheet annotation and diagram title/label generation
- Dependencies: DATA, STABILITY
- Confidence: high
- Classification: label / annotation plotting

### DIAG-002: pressure distribution / force profile expressions

- Sheet: Diagrams
- Range: D24 onward (sample values shown in inventory)
- Representative formulas:
  - `=IF(ABS(ECCY)>(B/1000)/6,IF(XX>(B/1000/2-ABS(ECCY))*3,0,(((B/1000/2-ABS(ECCY))*3-XX)/((B/1000/2-ABS(ECCY))*3))*BP),((VL/` 
  - `=IF(ECCY<0,B/1000-B/1000/50*B26,B/1000/50*B26)`
  - `=IF(L26*B/50<(BI-B/50),B/1000/50,0)`
- Changing variables: `XX`, `ECCY`, `B`, `BI`, `BP`, `VL`, `L26`
- Fixed variables: geometry and force relationships embedded in formulas
- Likely purpose: plot pressure or stress distribution across a base width profile
- Dependencies: STABILITY, DATA
- Confidence: medium
- Classification: pressure distribution / base-pressure plot

### DIAG-003: geometry sweep / x-axis parameter expressions

- Sheet: Diagrams
- Range: several formula rows along a repeating x-axis pattern
- Representative pattern: repeated use of `XX`, `B/1000`, `ECCY`, `BP`, `VL`, `L26`, and `BI`
- Likely purpose: generation of a distributed diagram across the wall base or section
- Dependencies: geometry and stability resultants
- Confidence: medium
- Classification: geometry plotting / parameter sweep

## Interpretation

The formulas are not treated as 668 distinct engineering calculations. Instead, they are clustered into a smaller number of repeated diagram-generation patterns. The workbook evidence supports a plotting/visualization block, not separate design calculations.

## Status

- The Diagrams sheet is an output/visualization workbook, not a code reconciliation module.
- No new chart-plotting logic is implemented in this phase.
