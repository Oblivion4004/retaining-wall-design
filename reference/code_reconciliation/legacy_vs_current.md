# Legacy vs Current Requirements

## 1. Wall Height

### Legacy

DATA!L26

Formula:

=IF(H>3500+Tb,"WALL HEIGHT OVER 3.5m","")

The workbook explicitly flags a wall-height condition around 3.5 m.

### Current system requirement

The new application must not inherit this arbitrary spreadsheet restriction.

Wall height must instead be validated through:

- geometry
- structural behavior
- stability
- applicable engineering/code requirements

### Status

NEW REQUIREMENT

---

## 2. Multiple Basement Props

### Legacy

The workbook does not establish a generalized arbitrary-support model.

### Current system requirement

The system shall support an arbitrary number of supports.

Example:

Support 1 → z = 1.5 m
Support 2 → z = 4.0 m
Support 3 → z = 6.5 m
Support 4 → z = 8.5 m

The support list must be dynamic.

### Status

NEW REQUIREMENT

---

## 3. Wall Segmentation

The wall shall be divided using:

- base elevation
- support elevations
- wall-top elevation

Example:

0.0 → 1.5
1.5 → 4.0
4.0 → 6.5
6.5 → 8.5
8.5 → H

Each segment must retain references to its adjacent supports.

### Status

NEW REQUIREMENT

---

## 4. Segment-wise Slenderness

### Legacy

No clearly identifiable legacy slenderness calculation was recovered.

### Current system requirement

The applicable slenderness check must be performed for each relevant wall
segment using its actual support conditions.

The system must not automatically use the full wall height as the effective
height for every segment.

The exact effective-length and slenderness methodology remains OPEN until the
applicable Indian structural provisions are established.

### Status

NEW REQUIREMENT

---

## 5. Earth Pressure

### Legacy

Earth-pressure-related calculations exist in DATA.

### Current system requirement

The new system shall explicitly model:

- soil parameters
- retained height
- pressure condition
- surcharge
- groundwater
- pressure distribution
- resultant
- point of application

### Status

OPEN

---

## 6. Groundwater

### Legacy

Groundwater-dependent formulas exist.

### Current system requirement

Groundwater shall be an explicit design input.

The system should distinguish:

- soil pressure
- hydrostatic water pressure
- drainage condition
- water level
- uplift where applicable

### Status

OPEN

---

## 7. Load Combinations

### Legacy

The workbook uses factors including:

1.4
1.6

### Current system requirement

Load combinations must be explicitly defined from the applicable current
design basis.

Legacy factors must not be copied blindly.

### Status

OPEN

---

## 8. Stability

The new system must explicitly establish applicable checks including, where
relevant:

- sliding
- overturning
- bearing
- eccentricity/resultant location
- water/uplift effects

### Status

OPEN

---

## 9. Structural Design

The new system should separate:

- stem
- heel
- toe
- shear key where applicable
- reinforcement
- detailing
- serviceability

### Status

OPEN

---

## 10. Crack Width

The legacy Crackwidth sheet contains 52 formulas.

The new calculation must be established from the applicable current
serviceability requirements rather than copied blindly.

### Status

OPEN