# Geometry and Support Model — New System

## 1. Purpose

Define the generalized geometry and support representation for the new
retaining-wall design system.

The legacy Excel workbook is used only as a reference.

The new system must not inherit arbitrary spreadsheet limitations.

---

# 2. Coordinate Convention

Use a vertical elevation coordinate.

Base datum:

z = 0.0 m

Wall top:

z = H

where H is the total wall height.

All support elevations are measured from the same base datum.

Therefore:

0 <= support.elevation <= H

---

# 3. Wall Geometry

The wall geometry shall be explicitly represented.

Required geometry inputs:

- total wall height H
- stem thickness
- base thickness
- base width
- heel width
- toe width

Optional geometry:

- shear key
- stepped geometry
- varying stem thickness
- other project-specific geometry

The exact required geometry depends on wall type.

---

# 4. Wall Height

The new system shall not inherit the legacy 3.5 m workbook restriction.

Wall height shall be validated for:

- positive value
- geometrical consistency
- support placement
- structural design applicability
- stability applicability
- code requirements

A large wall height is not automatically invalid merely because the legacy
workbook flags heights above 3.5 m.

---

# 5. Supports

Supports shall be represented as a dynamic collection.

Conceptually:

supports = [
    Support(...),
    Support(...),
    Support(...),
]

The system must not use fixed fields such as:

prop_1
prop_2
prop_3

---

# 6. Support Properties

Each support should have:

- unique identifier
- support type
- elevation
- optional stiffness/property data
- optional design force data
- optional metadata

Example:

Support(
    id="S1",
    type="PROP",
    elevation=1.5
)

---

# 7. Support Elevation Rules

A support elevation must satisfy:

0 <= elevation <= H

Duplicate support elevations are invalid.

Support ordering must be deterministic.

Input order must not affect the canonical structural representation.

---

# 8. Boundary Supports

A support at:

z = 0

or:

z = H

is geometrically valid.

However, its structural interpretation depends on the support type and
calculation model.

A boundary support must not automatically be interpreted as a fixed or
pinned support.

---

# 9. Wall Segmentation

The wall shall be divided into structural segments using:

1. base elevation
2. support elevations
3. wall-top elevation

Example:

H = 10.0 m

Supports:

1.5 m
4.0 m
6.5 m
8.5 m

Segments:

Segment 1:
0.0 → 1.5 m

Segment 2:
1.5 → 4.0 m

Segment 3:
4.0 → 6.5 m

Segment 4:
6.5 → 8.5 m

Segment 5:
8.5 → 10.0 m

---

# 10. Segment Representation

Each segment shall contain:

- segment ID
- lower elevation
- upper elevation
- segment height
- lower support reference
- upper support reference

Example:

Segment(
    id="SEG-01",
    lower_elevation=0.0,
    upper_elevation=1.5,
    lower_support=None,
    upper_support="S1"
)

---

# 11. Segment Height

For every segment:

segment_height =
upper_elevation - lower_elevation

Segment height must be greater than zero.

Zero-length segments must never be generated.

---

# 12. Support References

The segment model must retain the actual adjacent support references.

For example:

Segment 2:

lower_support = S1
upper_support = S2

The support references are structural relationships only.

They do not automatically define effective length.

---

# 13. Effective Length

Effective length must NOT be inferred merely from:

segment height

or:

distance between supports.

The applicable structural methodology must be established during the
code-reconciliation phase.

The geometry layer therefore stores support relationships but does not perform
slenderness calculations.

---

# 14. Multiple Basement Levels

The model shall support any reasonable number of basement/support levels.

Example:

Wall H = 15 m

Supports:

2.5 m
5.0 m
8.0 m
11.5 m
14.0 m

The segmentation engine must automatically generate:

0 → 2.5
2.5 → 5.0
5.0 → 8.0
8.0 → 11.5
11.5 → 14.0
14.0 → 15.0

No hard-coded maximum number of supports shall exist in the domain model.

---

# 15. Future Slenderness Requirement

Each structural segment must be capable of receiving its own applicable
slenderness/effective-length analysis.

The geometry layer shall therefore expose:

- segment height
- lower support
- upper support
- support types

to the later structural calculation layer.

The geometry layer must not decide the final slenderness formula.

---

# 16. Soil Geometry

The future model must allow soil geometry to be represented independently
from the structural wall geometry.

Potential inputs include:

- retained soil level
- ground surface elevation
- excavation level
- soil layer boundaries
- groundwater level

These must use the same coordinate convention.

---

# 17. Groundwater

Groundwater elevation shall be represented explicitly.

Groundwater is not a wall-height property.

It is an environmental/geotechnical input.

The groundwater model will later determine how hydrostatic pressure is applied.

---

# 18. Validation

The geometry layer shall validate:

- H > 0
- positive required dimensions
- support elevation >= 0
- support elevation <= H
- no duplicate support elevations
- no zero-length segments
- deterministic support ordering

---

# 19. Deliberately Not Defined Yet

The following are intentionally unresolved:

- effective length
- support stiffness
- prop force calculation
- earth-pressure coefficient
- active/at-rest pressure selection
- seismic pressure
- soil-structure interaction
- load combinations
- slenderness formula

These belong to later engineering/code-reconciliation phases.

---

# 20. Design Principle

The new application should model the physical retaining-wall system rather than
imitate the layout limitations of the legacy Excel workbook.