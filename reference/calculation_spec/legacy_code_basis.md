# Legacy code basis

## Status

- Documented from workbook text, Notes sheet, and formula evidence only.
- No code references are inferred; only explicit workbook documentation is recorded.
- The following code references are supported by workbook evidence.

## Workbook disclaimer and lineage

Code/reference: British Cement Association / Reinforced Concrete Council

Location: Notes!B2

Evidence: Notes sheet text states "All advice or information from the British Cement Association and/or Reinforced Concrete Council is intended for those who will evaluate the..."

Affected workbook area: entire workbook

Status: Workbook is stated to be based on BCA/RCC guidance, not on modern Indian Standards.

## Workbook version history

Code/reference: RCC61 Basement Wall.xls v1.0

Location: Notes!C17

Evidence: Notes sheet revision history shows "RCC61 v1.0 - First public release" dated 1999.

Affected workbook area: entire workbook foundation

Status: The workbook originates from legacy 1999 RCC/BCA design guidance.

## No explicit Indian-code references

The Phase 2A extraction found no explicit references to:

- IS 14458 family — Retaining Wall for Hill Area — Guidelines
- IS 1893 family — Criteria for Earthquake Resistant Design of Structures
- IS 1904 — General Requirements for Design and Construction of Foundations in Soils — Code of Practice
- IS 456 — Plain and Reinforced Concrete — Code of Practice
- IS 6403 — Code of Practice for Determination of Bearing Capacity of Shallow Foundations

Important:

These standards are NOT claimed to be applicable to the legacy workbook.

They are listed only to correct the standard descriptions and identify
candidate standards for the separate Phase 4 Indian-code reconciliation.

The legacy workbook itself does not explicitly cite these Indian Standards.

The workbook does not appear to have been reconciled to Indian Standards.

## Concrete strength verification

Code/reference: Concrete strength range limits

Location: DATA!L29

Evidence: Formula `=IF(OR(C29>99,C29<25),"UNREASONABLE fcu","")` imposes hard limits on concrete strength (fcu).

Affected workbook area: material validation

Status: The workbook uses practical bounds for concrete strength (25–99 MPa) but does not cite a specific code basis for these limits.

## Steel strength verification

Code/reference: Steel strength range limits

Location: DATA!L30

Evidence: Formula `=IF(OR(C30>500,C30<250),"CHECK fy","")` imposes bounds on steel yield strength (fy).

Affected workbook area: material validation

Status: The workbook uses practical bounds for steel strength (250–500 MPa) but does not cite a specific code basis for these limits.

## Cover validation

Code/reference: Cover upper limit

Location: DATA!L31

Evidence: Formula `=IF(F31>40,"COVER > 40 mm","")` flags cover values exceeding 40 mm.

Affected workbook area: reinforcement protection

Status: The workbook imposes a practical limit on cover depth (40 mm) but does not cite a specific code basis.

## Wall height check

Code/reference: Wall height hard limit

Location: DATA!L26

Evidence: Formula `=IF(H>3500+Tb,"WALL HEIGHT OVER 3.5m","")` flags walls taller than 3.5 m.

Affected workbook area: geometry validation

Status: The workbook contains a hard-coded height restriction (3.5 m) but does not cite a specific code basis.

## Load combination multipliers

Code/reference: Load combination factors

Location: DESIGN!J10

Evidence: Formula `=IF(G10>1.4*WGK+1.6*WQK,"OK","FAIL")` uses load factors 1.4 and 1.6.

Affected workbook area: structural design

Status: The workbook uses the load factors 1.4 (dead) and 1.6 (live), consistent with legacy British design practice, but does not cite a specific code basis.

## Summary

The workbook's explicit engineering basis is:

1. British Cement Association / Reinforced Concrete Council guidance (1999)
2. No explicit Indian-Standard references found in formulas, notes, or cell labels
3. Practical numeric bounds are embedded as hard-coded limits without stated code justification

All numeric coefficients (such as 2/3 in earth-pressure reduction, 0.1 in design checks, 200000 in crack-width formulas) are treated as legacy workbook values without code verification in this phase.
