# Stability specification

## Status

- Verified from workbook evidence.
- This section records the workbook’s actual stability formulas and status checks without implementing new engineering calculations.

## Workbook stability evidence

The workbook contains a STABILITY sheet with many formulas that tie back to DATA, WEIGHT, and DESIGN values.

### Primary stability formulas

- STABILITY!K8: `=IF(K53="OK","OK","FAILURE")`
- STABILITY!K53: workbook status cell; exact legacy logic is not independently decoded from the inventory, but it is downstream of stability checks
- STABILITY!K60: `=IF(G57*J55>ABS(G58),"FAIL .. but","OK")`
- STABILITY!G53: `=IF(ABS(ECCY)>B/1000/2,"BEARING FAIL",IF(ABS(ECCY)>(B/1000)/6,(2*VL)/(3*((B/1000)/2-ABS(ECCY))),(VL/(B/1000)*(1+(6*ABS(ECCY))/(B/1000)))))`
- STABILITY!E40, E44: eccentricity/offset inputs
- STABILITY!M15..M17: distributed pressure/moment-related terms

## Stability blocks identified

### STAB-001: overall stability status

- Legacy sheet: STABILITY
- Legacy cells: K8, K53, K60
- Formula: `=IF(K53="OK","OK","FAILURE")` and `=IF(G57*J55>ABS(G58),"FAIL .. but","OK")`
- Inputs: `K53`, `G57`, `J55`, `G58`
- Purpose: final workbook status checks for stability and a secondary fail message
- Dependencies: workbook status cells and force/eccentricity terms
- Confidence: high
- Status: document only

### STAB-002: bearing / eccentricity check

- Legacy sheet: STABILITY
- Legacy cell: G53
- Formula: `=IF(ABS(ECCY)>B/1000/2,"BEARING FAIL",IF(ABS(ECCY)>(B/1000)/6,(2*VL)/(3*((B/1000)/2-ABS(ECCY))),(VL/(B/1000)*(1+(6*ABS(ECCY))/(B/1000)))))`
- Inputs: `ECCY`, `B`, `VL`
- Purpose: workbook appears to calculate bearing/eccentricity behavior or a limiting condition
- Dependencies: geometry and resultant load terms
- Confidence: medium
- Status: legacy-only documentation

### STAB-003: pressure-resultant terms

- Legacy sheet: STABILITY
- Legacy cells: M15–M17 and adjacent rows
- Formula examples:
  - `=((HE-Tb/2)/1000)*q*Ka-COH*Kac)*(HE-Tb/2)/2/1000`
  - `=((Hw-Tb/2)/1000)*(q-QS)*Ka*(Hw-Tb/2)/1000/2`
- Inputs: `HE`, `Tb`, `q`, `Ka`, `COH`, `Kac`, `Hw`, `QS`
- Purpose: workbook generates pressure-resultant or moment-type terms for stability evaluation
- Dependencies: DATA and design parameters
- Confidence: medium
- Status: legacy-only documentation

## Not assumed

This phase does not assume that the workbook contains modern, code-appropriate sliding, overturning, and bearing calculations in a normalized sense. The workbook clearly contains status messaging and force terms, but the exact engineering classification is left as legacy evidence only.
