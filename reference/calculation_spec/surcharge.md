# Surcharge specification

## Status

- Documented from workbook evidence only.
- No engineering interpretation is added without code justification.

## Workbook evidence

The workbook contains formulas with variables `q` and `QS`.

### Legacy mathematical behavior

**Formula: DATA!M50 (excerpt)**
```
=Ka*q*((H-Hw)/1000)^2/2+Ka*q*(H-Hw)/1000*(Hw/1000)+Ka*QS*(Hw/1000)^2/2-...
```
Legacy behavior: `q` and `QS` are multiplied by various height and Ka terms.
Engineering interpretation: UNCERTAIN; distinction between `q` and `QS` is not documented.
Confidence: Low

**Formula: STABILITY!M16 (excerpt)**
```
=((Hw-Tb/2)/1000)*(q-QS)*Ka*(Hw-Tb/2)/1000/2
```
Legacy behavior: computes a term using difference `(q-QS)`.
Engineering interpretation: UNCERTAIN; reason for subtraction is not documented.
Confidence: Low

## Traceability

- Legacy sheet: DATA / STABILITY
- Inputs: `q`, `QS`, `Ka`, `H`, `Hw`, `Tb`
- Used in formulas: M50, N50, M16

## Notes

1. The workbook does not define what `q` and `QS` represent.
2. Numerical coefficients are not justified by code references.
3. The exact load combination method is not documented.
