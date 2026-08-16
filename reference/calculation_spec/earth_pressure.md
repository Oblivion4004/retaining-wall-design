# Earth pressure specification

## Status

- Documented from legacy workbook formulas only.
- No engineering interpretation is added beyond workbook evidence.
- Engineering meaning requires code reconciliation in a future phase.

## Workbook evidence

The workbook contains numeric expressions that use variables named `Ka`, `q`, `H`, `Hw`, `QS`, `COH`, and `Kac`.

### Legacy mathematical behavior — EARTH-001

**Formula: DATA!M50**

```
=Ka*q*((H-Hw)/1000)^2/2+Ka*q*(H-Hw)/1000*(Hw/1000)+Ka*QS*(Hw/1000)^2/2-COH*Kac*H/1000
```

**Legacy mathematical behavior:**
- Multiplies `Ka` by various power and height expressions.
- Subtracts a term involving `COH` and `Kac`.
- Combines terms with powers and scaling by 1000.

**Engineering interpretation:**
The formula structure suggests pressure or force resultant terms, but the exact engineering meaning (active pressure, passive pressure, earth thrust, etc.) is not stated in the workbook.

**Confidence:**
Low. Formula structure is clear, but engineering category is uncertain.

### Legacy mathematical behavior — EARTH-002

**Formula: DATA!K40**

```
=IF(Hw>0,2/3*q,q)
```

**Legacy mathematical behavior:**
- If groundwater height `Hw` is greater than 0, returns 2/3 times the surcharge `q`.
- Otherwise returns `q`.

**Engineering interpretation:**
Possible reduction of surcharge when water is present; exact reason for 2/3 factor is not documented.

**Confidence:**
Low. Formula logic is clear, but engineering rationale is not stated.

### Legacy mathematical behavior — EARTH-003

**Formulas: STABILITY!M15, M16, M17**

```
M15: =(((HE-Tb/2)/1000)*q*Ka-COH*Kac)*(HE-Tb/2)/2/1000
M16: =((Hw-Tb/2)/1000)*(q-QS)*Ka*(Hw-Tb/2)/1000/2
M17: =(0.25*q*M23^2/2)
```

**Legacy mathematical behavior:**
These are distributed pressure or moment-like expressions combining height (`HE`, `Hw`, `Tb`), pressure (`q`, `QS`), and coefficient (`Ka`) terms.

**Engineering interpretation:**
The formulas suggest distributed load or moment calculations, but the exact stability role is not labeled in the workbook.

**Confidence:**
Low. Formulas are technical but unlabeled in the workbook.

## Calculation blocks (legacy evidence only)

### Block EARTH-001: pressure-resultant expression

- Legacy sheet: DATA
- Legacy cells: M50, N50
- Input variables: `Ka`, `q`, `H`, `Hw`, `QS`, `COH`, `Kac`
- Legacy mathematical output: numeric value from M50; comparison logic from N50
- Engineering classification: UNCERTAIN (possibly active pressure, passive pressure, or net resultant; requires code verification)
- Confidence: Low
- Status: workbook evidence only; no code justification provided

### Block EARTH-002: conditional pressure term

- Legacy sheet: DATA
- Legacy cell: K40
- Input variables: `Hw`, `q`
- Legacy mathematical behavior: returns 2/3*q if Hw > 0, else q
- Engineering interpretation: UNCERTAIN (possible water-pressure reduction factor, but reason not documented)
- Confidence: Low
- Status: workbook evidence only

### Block EARTH-003: distributed pressure in stability

- Legacy sheet: STABILITY
- Legacy cells: M15, M16, M17, and adjacent rows
- Input variables: `HE`, `Tb`, `q`, `Ka`, `COH`, `Kac`, `Hw`, `QS`, `M23`
- Legacy mathematical behavior: series of height-scaled and pressure-weighted expressions
- Engineering interpretation: UNCERTAIN (possibly distributed active pressure terms, but exact role is not documented)
- Confidence: Low
- Status: workbook evidence only

## Important notes

1. No hard-coded numeric coefficient (such as 2/3, 1000, 0.5, etc.) is justified in this phase.
2. The variable names (`Ka`, `q`, `QS`, etc.) suggest engineering categories, but the exact formulation and code compliance are not verified.
3. This phase records what the workbook contains; it does NOT reconcile these formulas to Indian Standards or other design codes.
4. Any assertion that these formulas represent a specific design method (e.g., Rankine, Coulomb) is left for a code-reconciliation phase.
