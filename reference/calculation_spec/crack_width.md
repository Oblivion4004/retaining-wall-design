# Crack width specification

## Status

- Verified from workbook evidence.
- This section documents the crack-width calculation block actually present in the workbook, without implementing engineering code.

## Workbook block

The Crackwidth sheet contains 52 formulas and is a discrete serviceability/check block. It consumes input values from DATA and reinforcement information from DESIGN.

## Inputs

The crack-width calculations explicitly use:

- `FCU`
- `FY`
- `AS`, `ASS`, `ASBB`, `ASBT`
- `d`, `dd`, `DBB`, `DBT`
- `DIA`, `_DIA2`, `DIABB`, `DIABT`
- `CO`
- `Acr`
- `TW`
- `W`
- `STABILITY!E32`

## Important formulas

- `C8 = 200/((5.5*(FCU/1.5)^(1/2))/2)`
- `H8 = ABS(DESIGN!F33/DESIGN!E44)*AS`
- `J8 = 2/3*FY*H8/AS`
- `L8 = 100*AS/1000/d`
- `C10 = (-C8*C9+((C8*C9)^2+2*C8*C9)^(1/2))*d`
- `C12 = C8/200000*ABS(STABILITY!E32)*1000000/Crackwidth!C11*(d-Crackwidth!C10)`
- `C13 = (TW-C10)/(d-C10)*C12`
- `C14 = IF(W>1,1000*(TW-C10)^2/(3*200000*AS*(d-C10)),1.5*1000*(TW-C10)^2/(3*200000*AS*(d-C10)))`
- `C16 = (3*Acr*(C13-C14))/(1+2*(Acr-CO)/(TW-C10))`

## Intermediate calculations

The workbook breaks the crack-width work into repeated sections for different reinforcement values (`AS`, `ASS`, `ASBB`, `ASBT`), with repeated formulas for `C8..C16` and corresponding `F8..F16` and `H8..H16` / `L8..L16` sections.

## Output logic

The workbook uses conditional checks in the Crackwidth sheet to represent limits and serviceability outcomes. The exact pass/fail conditions are left as legacy workbook evidence only, and no new output logic is implemented.

## Dependencies

- DATA: project metadata and key design inputs
- DESIGN: reinforcement geometry and stress terms
- STABILITY: force or moment terms used in crack calculations

## Status

The legacy workbook clearly contains a discrete Crackwidth calculation block. This document records the block and its workbook traceability only.
