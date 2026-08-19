# Indian Code Basis — RCC Retaining Wall Design

## Status

Phase 3B — Code Reconciliation

This document establishes the candidate Indian Standard basis for the
new retaining-wall calculation engine.

The legacy RCC61 workbook is treated only as a historical calculation
reference. Its formulas are not automatically adopted as current
Indian-code calculations.

---

# 1. Primary RCC Retaining-Wall Standard

## IS 14458 (Part 8):2025

Title:

Retaining Wall for Hill Area — Guidelines
Part 8 — Design of Reinforced Cement Concrete (RCC) Retaining Walls

Status:

Candidate primary retaining-wall design standard.

Scope relevance:

The standard covers RCC retaining walls including:

- L-type walls
- reverse L-type walls
- inverted T-type walls
- reverse inverted T-type walls
- counterfort walls
- buttressed retaining walls

Applicability to this project:

REQUIRES REVIEW.

Important:

The standard is specifically titled for retaining walls for hill areas.
The project is intended to support basement retaining-wall design.

Therefore, Part 8 must not be assumed to govern all basement-wall
situations without reviewing its scope and applicability.

---

# 2. Structural Concrete Standard

## IS 456:2000

Title:

Plain and Reinforced Concrete — Code of Practice

Status:

Candidate structural concrete design standard.

Use:

Potential basis for:

- flexural design
- shear design
- reinforcement requirements
- development and anchorage
- durability-related provisions
- serviceability
- concrete design parameters

Applicability:

REQUIRES REVIEW against IS 14458 Part 8 and the project wall type.

The latest applicable amendments must be considered.

---

# 3. Loads

## IS 875

Candidate references include:

### IS 875 (Part 1):1987

Dead loads / unit weights.

Potential use:

- concrete self-weight
- permanent structural loads
- material unit weights where applicable

Status:

REQUIRES REVIEW.

### IS 875 (Part 2):1987

Imposed loads.

Potential use:

- surcharge/load cases where the project loading scenario corresponds
  to imposed building loads.

Status:

REQUIRES REVIEW.

The legacy workbook's load factors must NOT be automatically reused.

---

# 4. Earthquake Loading

## IS 1893

Earthquake provisions must be reviewed separately.

The current IS 1893 framework has undergone revisions, including
retaining-wall-related provisions.

The project must establish:

- applicable part
- retaining-wall applicability
- seismic earth pressure methodology
- seismic load combinations
- soil parameters
- groundwater treatment
- dynamic earth pressure assumptions

Status:

OPEN.

No seismic calculation is to be implemented until the applicable
provisions have been verified.

---

# 5. Soil / Geotechnical Basis

The calculation engine requires a clearly defined geotechnical basis for:

- soil unit weight
- friction angle
- cohesion
- groundwater
- bearing capacity
- interface friction
- foundation parameters
- allowable or factored bearing resistance
- soil classification

Candidate Indian Standards must be reviewed based on the actual
geotechnical design requirements.

Status:

OPEN.

No soil-design assumption is to be invented from the legacy workbook.

---

# 6. Retaining-Wall Stability

The new engine must separately evaluate:

## Sliding

Required inputs and methodology:

- horizontal earth pressure
- water pressure
- surcharge
- vertical stabilizing loads
- base friction
- passive resistance, if permitted
- applicable load combinations
- required safety criterion

Status:

OPEN.

## Overturning

Required:

- stabilizing moments
- overturning moments
- resultant location
- applicable load combinations
- required safety criterion

Status:

OPEN.

## Bearing

Required:

- resultant vertical load
- eccentricity
- contact pressure distribution
- allowable/factored bearing resistance
- applicable geotechnical criteria

Status:

OPEN.

No legacy factor of safety is automatically transferred.

---

# 7. Structural Design

The structural design engine will eventually cover:

- stem
- toe
- heel
- shear key where applicable
- reinforcement
- flexure
- shear
- development length
- anchorage
- minimum reinforcement
- crack width/serviceability

Candidate basis:

- IS 14458 Part 8:2025
- IS 456:2000
- other applicable standards identified during reconciliation

Status:

OPEN.

---

# 8. Multiple Props / Basement Supports

The new system must support:

- zero props
- one prop
- two props
- multiple props
- arbitrary support elevations
- different support types
- support-specific properties

The legacy workbook's fixed support assumptions must NOT be inherited.

The wall shall be divided into structural segments using support
elevations.

Example:

Wall height = 10 m

Supports:

- 2 m
- 5 m
- 8 m

Segments:

- 0–2 m
- 2–5 m
- 5–8 m
- 8–10 m

---

# 9. Segment-Wise Slenderness

Slenderness shall be evaluated for each structural segment rather than
using a single global wall-height check.

For every segment the engine must determine:

- segment height
- lower restraint
- upper restraint
- support condition
- effective length / effective height according to the applicable
  provisions
- slenderness ratio
- governing classification/check

The legacy 3.5 m wall-height restriction must NOT be inherited.

The exact slenderness provisions remain OPEN pending code verification.

---

# 10. Legacy Workbook

Legacy workbook:

RCC61 Basement Wall

Revision:

RCC61 v1.0

Year:

1999

Legacy basis:

British Cement Association / Reinforced Concrete Council.

The workbook is used for:

- formula discovery
- dependency discovery
- historical behavior
- input/output identification
- regression/reference testing

It is NOT treated as the current Indian-code calculation basis.

---

# 11. Legacy Formulas That Must Not Be Automatically Reused

The following must remain classified as legacy until independently
verified:

- legacy Ka/Kac equations
- hard-coded 3.5 m wall-height restriction
- legacy load factors
- hard-coded material limits
- legacy stability factors
- legacy crack-width equations
- legacy empirical coefficients
- fixed support assumptions

No legacy coefficient becomes a current design coefficient merely because
it appears repeatedly in the workbook.

---

# 12. Current Implementation Rule

Before implementing any engineering formula:

1. Identify the applicable Indian Standard.
2. Identify the relevant clause/provision.
3. Verify the scope and applicability.
4. Record the engineering interpretation.
5. Define the required inputs.
6. Define the calculation equation.
7. Define units.
8. Define validation limits.
9. Create calculation tests.
10. Only then implement the Python calculation.

---

# 13. Current Status

| Calculation | Status |
|---|---|
| Earth pressure | OPEN |
| Water pressure | OPEN |
| Surcharge | OPEN |
| Weights | OPEN |
| Sliding | OPEN |
| Overturning | OPEN |
| Bearing | OPEN |
| Structural design | OPEN |
| Slenderness | OPEN |
| Crack width | OPEN |
| Seismic | OPEN |

No engineering calculation is considered implemented until the
applicable code basis has been verified.