# Water pressure specification

## Status

- Documented from workbook evidence only.
- This file records workbook formulas that contain a variable `Hw`.
- No engineering interpretation is added without code justification.

## Workbook evidence

The workbook contains formulas with a variable named `Hw`.

### Legacy mathematical behavior

**Formula: DATA!K40**
```
=IF(Hw>0,2/3*q,q)
```
Legacy behavior: If `Hw` > 0, returns 2/3*q; otherwise returns q.
Engineering interpretation: UNCERTAIN; reason for 2/3 factor is not documented.
Confidence: Low

**Formulas in DATA!M50 and STABILITY!M16**
```
DATA!M50: =Ka*q*((H-Hw)/1000)^2/2+...
STABILITY!M16: =((Hw-Tb/2)/1000)*(q-QS)*Ka*...
```
Legacy behavior: `Hw` is used as a scaling variable in height-related expressions.
Engineering interpretation: UNCERTAIN; meaning of `Hw` is not explicitly stated.
Confidence: Low

## Traceability

- Legacy sheet: DATA / STABILITY
- Legacy cells: K40, M50, M16
- Variables: `Hw`, `q`, `QS`, `Ka`, `COH`, `Kac`, `H`, `HE`, `Tb`

## Notes

- The workbook does not define what `Hw` represents.
- No water-pressure model or code basis is documented.
